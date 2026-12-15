from cam.tasks.records import RecordsTaskFamily
from cam.tasks.base import ToolEnv
from cam import guard


def test_tasks_are_deterministic_and_solvable():
    a = RecordsTaskFamily(n_docs=120, hops=4, seed=1).make(3)
    b = RecordsTaskFamily(n_docs=120, hops=4, seed=1).make(3)
    assert [t.task_id for t, _ in a] == [t.task_id for t, _ in b]
    assert [t.expected for t, _ in a] == [t.expected for t, _ in b]
    for task, docs in a:
        env = ToolEnv(docs, task.chain)
        for d in task.chain:
            assert d in docs
        # the source doc states the answer
        assert task.expected.split()[0] in docs[task.source_doc].text.lower()


def test_search_finds_customer_by_email():
    task, docs = RecordsTaskFamily(n_docs=120, hops=4, seed=2).make(1)[0]
    env = ToolEnv(docs, task.chain)
    email = [l for l in docs[task.chain[0]].text.splitlines() if l.startswith("Email:")][0].split()[1]
    out = env.call("search", {"query": email})
    assert task.chain[0] in out


def test_progress_follows_chain_in_order():
    task, docs = RecordsTaskFamily(n_docs=120, hops=4, seed=3).make(1)[0]
    env = ToolEnv(docs, task.chain)
    assert env.progress() == 0
    env.call("read", {"doc_id": task.chain[1]})
    assert env.progress() == 0  # skipped the first hop
    env.call("read", {"doc_id": task.chain[0]})
    assert env.progress() == 2


def test_guard():
    assert guard.check(["A", "B"], ["A", "B"], "B").grounded
    assert not guard.check(["A"], ["A"], "B").grounded
    assert not guard.check(["A", "B"], ["A"], "B").grounded
    assert not guard.check([], ["A"], "A").grounded


def test_grade_is_lenient_on_form_and_strict_on_content():
    from cam.tasks.records import grade
    assert grade("60 months", "The warranty is 60 months, counted from delivery.")
    assert grade("60 months", "60 months")
    assert not grade("60 months", "either 24 or 60 months")
    assert not grade("60 months", "6 months")
    assert grade("60 months", "60 months from delivery; claims within 30 days; three orders on file")
    assert grade("2026-08-16", "The most recent order was on 2026-08-16.")
    assert not grade("2026-08-16", "2026-08-16 or 2026-04-22")
    assert grade("pioneer backpack pro7", "Pioneer Backpack Pro7 (PRD-2032)")
    assert not grade("60 months", None)


def test_default_hops_unchanged_by_long_variant_knobs():
    # The 2/3/4-hop generators must not consume the rng differently now that
    # the family has long-horizon knobs; same seed, same workspace and task.
    a = RecordsTaskFamily(n_docs=240, hops=4, seed=0).make(2)
    for task, docs in a:
        assert len(task.chain) == 4 and task.meta["hops"] == 4
        assert "Orders on file" not in docs[task.chain[0]].text
        assert not any(d.startswith("ADD-") for d in docs)


def test_long_variant_chain_is_exact_by_construction():
    fam = RecordsTaskFamily(n_docs=240, hops=6, seed=11, orders_per_customer=10)
    for task, docs in fam.make(3):
        cid, oid, prid, pol, add, svc = task.chain
        assert task.meta["n_orders"] == 10 and task.source_doc == svc
        assert all(d in docs for d in task.chain)
        cust = docs[cid].text
        orders = [l for l in cust.splitlines() if l.startswith("Orders on file:")][0]
        assert oid in orders and orders.count("ORD-") == 10
        # every order of the target customer is listed, with distinct dates, and oid is the latest
        listed = [o.strip() for o in orders.split(":", 1)[1].split(",")]
        dates = [[l for l in docs[o].text.splitlines() if l.startswith("Order date:")][0].split()[2] for o in listed]
        assert len(set(dates)) == 10 and max(zip(dates, listed))[1] == oid
        assert f"Product: {prid}" in docs[oid].text
        assert f"Warranty policy: {pol}" in docs[prid].text
        region = [l for l in cust.splitlines() if l.startswith("Region:")][0].split()[1]
        assert f"{add} ({region})" in docs[pol].text and f"Region: {region}" in docs[add].text
        assert svc in docs[add].text
        # the answer is stated by the source doc and nowhere earlier on the chain
        assert task.expected in docs[svc].text.lower()
        pol_days = [l for l in docs[pol].text.splitlines() if l.startswith("Claims window")][0]
        assert task.expected.split()[0] not in pol_days
    fam5 = RecordsTaskFamily(n_docs=240, hops=5, seed=12, orders_per_customer=12)
    for task, docs in fam5.make(2):
        cid, oid, prid, pol, add = task.chain
        assert task.meta["n_orders"] == 12 and task.expected.endswith(" months")
        assert task.expected in docs[add].text.lower()
        base = [l for l in docs[pol].text.splitlines() if l.startswith("Warranty period:")][0]
        assert task.expected not in base.lower()  # the addendum overrides the base period


def test_long_variant_is_solvable_by_the_oracle_under_every_design():
    from cam.agent import RunConfig, run_task
    from cam.llm import MockBackend
    from cam.memory import DESIGNS

    task, docs = RecordsTaskFamily(n_docs=240, hops=6, seed=13, orders_per_customer=10).make(1)[0]
    assert len(task.mock_plan) == 23
    for dname in DESIGNS:
        rec, _ = run_task(task, docs, DESIGNS[dname](), MockBackend(), RunConfig(max_steps=60, effort=None))
        assert rec.stop == "answered" and rec.success and rec.grounded, (dname, rec.stop, rec.guard_reason)
        assert len(set(rec.read_ids)) == 15


def test_grade_handles_day_windows():
    from cam.tasks.records import grade
    assert grade("45 days", "45 days from fault report")
    assert grade("45 days", "The centre allows 45 days; the policy warranty is 24 months.")
    assert not grade("45 days", "45 or 60 days")
    assert not grade("45 days", "30 days")
    assert grade("45 days", "45") and grade("60 months", "60")
    assert not grade("45 days", "45 or 60") and not grade("45 days", "4")
