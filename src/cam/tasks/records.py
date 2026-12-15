"""Synthetic long-horizon lookup tasks over a workspace of business records.

A task is a chain of k hops (customer -> order -> product -> policy ...)
through verbose documents padded with distractor fields, among many
distractor documents. Ground truth is known by construction, so grading is
exact and the citation guard can check the answer's source.

Two knobs set the horizon. `hops` is the chain length (2 to 6): the 5-hop
chain continues from the policy to the regional warranty addendum for the
customer's region, and the 6-hop chain from the addendum to the service
centre that handles its claims. `orders_per_customer` gives the target
customer exactly that many orders, listed on the customer record without
dates, so the agent must read every one to find the most recent; with 10 to
20 orders the context grows faster than the per-step overhead.

The family is deliberately simple: the research question is what the memory
layer does to cost, not whether the model can do the lookups.
"""
from __future__ import annotations

import json
import random
from typing import Any

from .base import Doc, Task

_FIRST = ["Aisha", "Ben", "Chen", "Dana", "Elif", "Farid", "Gita", "Hugo", "Ines", "Jun", "Kofi", "Lena", "Mina", "Noor", "Omar", "Priya", "Quinn", "Rosa", "Sven", "Tara"]
_LAST = ["Okafor", "Lindqvist", "Nakamura", "Haddad", "Moreau", "Petrov", "Santos", "Kowalski", "Mbeki", "Fischer", "Rahimi", "Oyelaran", "Dubois", "Ivanova", "Larsen", "Nguyen", "Abbas", "Costa", "Meyer", "Reddy"]
_PRODUCT_WORDS = ["Thermal", "Compact", "Field", "Studio", "Arc", "Nimbus", "Delta", "Quartz", "Harbor", "Pioneer"]
_PRODUCT_KINDS = ["Kettle", "Router", "Monitor", "Backpack", "Headset", "Lamp", "Scale", "Drill", "Speaker", "Printer"]
_REGIONS = ["NSW", "VIC", "WA", "QLD", "SA"]
_MONTHS = [6, 12, 18, 24, 36, 48, 60]
_POLICY_CLAIM_DAYS = [14, 30, 60]
_CENTRE_CLAIM_DAYS = [7, 10, 21, 45, 90]  # disjoint from the policy's own claims window
_FILLER = [
    "Internal reference numbers are assigned at creation and never reused.",
    "This record was last synchronised from the regional system overnight.",
    "Values marked as legacy are retained for audit and should not be edited.",
    "Contact preferences follow the account-level defaults unless overridden.",
    "Shipping carriers are selected automatically by destination and weight.",
    "Discount codes applied at checkout are recorded on the invoice, not here.",
    "Records in this workspace are read-only for support staff.",
    "Timestamps are stored in UTC and shown in the viewer's local time.",
]


class RecordsTaskFamily:
    name = "records"

    def __init__(self, n_docs: int = 240, hops: int = 4, seed: int = 0, filler_lines: int = 6,
                 orders_per_customer: int | None = None) -> None:
        if hops not in (2, 3, 4, 5, 6):
            raise ValueError("hops must be between 2 and 6")
        if orders_per_customer is not None and orders_per_customer < 1:
            raise ValueError("orders_per_customer must be at least 1")
        self.n_docs = n_docs
        self.hops = hops
        self.seed = seed
        self.filler_lines = filler_lines
        self.orders_per_customer = orders_per_customer

    # ---- workspace -------------------------------------------------------
    def build_workspace(self, rng: random.Random) -> tuple[dict[str, Doc], dict[str, Any]]:
        """`n_docs` counts customers, orders, products and policies. Chains of
        5 or 6 hops add one addendum per (policy, region) and, for 6 hops, one
        service centre per addendum, on top of that count."""
        n_pol = max(6, self.n_docs // 12)
        n_prod = max(10, self.n_docs // 5)
        n_cust = max(10, self.n_docs // 4)
        n_ord = self.n_docs - n_pol - n_prod - n_cust
        if self.orders_per_customer is not None and self.orders_per_customer > n_ord:
            raise ValueError(f"orders_per_customer={self.orders_per_customer} exceeds the {n_ord} orders in a {self.n_docs}-document workspace")
        docs: dict[str, Doc] = {}
        policies = []
        addenda: dict[tuple[str, str], tuple[str, int, str | None]] = {}  # (pol, region) -> (add id, months, centre id)
        for i in range(n_pol):
            pid = f"POL-{1000 + i}"
            months = rng.choice(_MONTHS)
            policies.append((pid, months))
            fields = [
                f"Policy id: {pid}",
                f"Warranty period: {months} months from delivery",
                f"Claims window after fault: {rng.choice(_POLICY_CLAIM_DAYS)} days",
                f"Coverage region: {rng.choice(['AU/NZ', 'EU', 'Americas', 'APAC'])}",
            ]
            if self.hops >= 5:
                ids = {reg: f"ADD-{4000 + i * len(_REGIONS) + j}" for j, reg in enumerate(_REGIONS)}
                fields.append("Regional addenda (state-specific terms override this policy): "
                              + ", ".join(f"{ids[reg]} ({reg})" for reg in _REGIONS))
                for j, reg in enumerate(_REGIONS):
                    addenda[(pid, reg)] = (ids[reg], rng.choice([m for m in _MONTHS if m != months]), None)
            docs[pid] = Doc(pid, f"Warranty policy {pid}", self._pad(rng, fields), "policy")
        for (pid, reg), (aid, months, _) in list(addenda.items()):
            centre = f"SVC-{7000 + int(aid[4:]) - 4000}" if self.hops >= 6 else None
            addenda[(pid, reg)] = (aid, months, centre)
            fields = [
                f"Addendum id: {aid}",
                f"Amends policy: {pid}",
                f"Region: {reg}",
                f"Warranty period in {reg}: {months} months from delivery",
            ]
            if centre:
                fields.append(f"Claims are lodged with regional service centre {centre}")
            docs[aid] = Doc(aid, f"Regional warranty addendum {aid} ({reg}) to {pid}", self._pad(rng, fields), "addendum")
            if centre:
                days = rng.choice(_CENTRE_CLAIM_DAYS)
                docs[centre] = Doc(centre, f"Service centre {centre} ({reg})", self._pad(rng, [
                    f"Service centre id: {centre}",
                    f"Handles claims under addendum: {aid}",
                    f"Region: {reg}",
                    f"Claims window: {days} days from fault report",
                    f"Phone: 1300 {rng.randint(100, 999)} {rng.randint(100, 999)}",
                ]), "centre")
        products = []
        for i in range(n_prod):
            prid = f"PRD-{2000 + i}"
            name = f"{rng.choice(_PRODUCT_WORDS)} {rng.choice(_PRODUCT_KINDS)} {rng.choice(['S', 'M', 'X', 'Pro'])}{rng.randint(1, 9)}"
            pol = rng.choice(policies)[0]
            products.append((prid, name, pol))
            docs[prid] = Doc(prid, f"Product {prid}: {name}", self._pad(rng, [
                f"Product id: {prid}",
                f"Name: {name}",
                f"Warranty policy: {pol}",
                f"Unit price: {rng.randint(20, 900)}.00",
                f"Weight: {rng.randint(1, 40) / 10:.1f} kg",
            ]), "product")
        customers = []
        regions: dict[str, str] = {}
        for i in range(n_cust):
            cid = f"CUS-{3000 + i}"
            fn, ln = rng.choice(_FIRST), rng.choice(_LAST)
            email = f"{fn.lower()}.{ln.lower()}{rng.randint(1, 99)}@example.com"
            customers.append((cid, email, f"{fn} {ln}"))
            tier = rng.choice(['standard', 'plus', 'business'])
            regions[cid] = rng.choice(_REGIONS)
            docs[cid] = Doc(cid, f"Customer {cid}: {fn} {ln}", self._pad(rng, [
                f"Customer id: {cid}",
                f"Name: {fn} {ln}",
                f"Email: {email}",
                f"Tier: {tier}",
                f"Region: {regions[cid]}",
            ]), "customer")
        focus: str | None = None
        focus_slots: set[int] = set()
        focus_dates: list[str] = []
        if self.orders_per_customer is not None:
            focus = rng.choice(customers)[0]
            focus_slots = set(rng.sample(range(n_ord), self.orders_per_customer))
            # Distinct dates so "most recent" is unambiguous by construction.
            days = rng.sample(range(10 * 28), self.orders_per_customer)
            focus_dates = [f"2026-{d // 28 + 1:02d}-{d % 28 + 1:02d}" for d in days]
            others = [c for c in customers if c[0] != focus]
        orders_by_customer: dict[str, list[tuple[str, str, str]]] = {}
        for i in range(n_ord):
            oid = f"ORD-{5000 + i}"
            if focus is not None and i in focus_slots:
                cid = focus
                prid = rng.choice(products)[0]
                date = focus_dates.pop()
            else:
                cid = rng.choice(others if focus is not None else customers)[0]
                prid = rng.choice(products)[0]
                date = f"2026-{rng.randint(1, 10):02d}-{rng.randint(1, 28):02d}"
            orders_by_customer.setdefault(cid, []).append((oid, prid, date))
            docs[oid] = Doc(oid, f"Order {oid}", self._pad(rng, [
                f"Order id: {oid}",
                f"Customer: {cid}",
                f"Product: {prid}",
                f"Order date: {date}",
                f"Status: {rng.choice(['delivered', 'shipped', 'processing'])}",
            ]), "order")
        if focus is not None:
            # Search returns at most 8 hits, so the customer record carries the
            # full list of order ids (without dates) for every customer.
            for cid, _, _ in customers:
                ids = [o[0] for o in orders_by_customer.get(cid, [])]
                rng.shuffle(ids)
                docs[cid].text += "\nOrders on file: " + (", ".join(ids) if ids else "none")
        meta = {
            "policies": policies,
            "products": products,
            "customers": customers,
            "orders_by_customer": orders_by_customer,
            "addenda": addenda,
            "regions": regions,
            "focus_customer": focus,
        }
        return docs, meta

    def _pad(self, rng: random.Random, fields: list[str]) -> str:
        lines = list(fields)
        for _ in range(self.filler_lines):
            lines.append(rng.choice(_FILLER))
        for _ in range(self.filler_lines):
            lines.append(f"{rng.choice(['Note', 'Flag', 'Legacy ref', 'Audit'])}: {rng.choice(['none', 'n/a', 'see system', 'pending review'])} ({rng.randint(100000, 999999)})")
        rng.shuffle(lines)
        return "\n".join(lines)

    # ---- tasks ------------------------------------------------------------
    def make(self, n_tasks: int) -> list[tuple[Task, dict[str, Doc]]]:
        out = []
        for i in range(n_tasks):
            rng = random.Random(f"{self.seed}-{i}")
            docs, meta = self.build_workspace(rng)
            task = self._make_task(rng, docs, meta, i)
            out.append((task, docs))
        return out

    def _make_task(self, rng: random.Random, docs: dict[str, Doc], meta: dict[str, Any], i: int) -> Task:
        # Chain: customer -> order -> product -> policy [-> addendum [-> service centre]]
        if meta.get("focus_customer"):
            cid, email, name = next(c for c in meta["customers"] if c[0] == meta["focus_customer"])
        else:
            cands = [c for c in meta["customers"] if meta["orders_by_customer"].get(c[0])]
            cid, email, name = rng.choice(cands)
        orders = sorted(meta["orders_by_customer"][cid], key=lambda o: o[2])
        oid, prid, date = orders[-1]
        prod = next(p for p in meta["products"] if p[0] == prid)
        pol = next(p for p in meta["policies"] if p[0] == prod[2])
        region = meta.get("regions", {}).get(cid)
        add = meta.get("addenda", {}).get((pol[0], region)) if self.hops >= 5 else None
        recent = "their most recent order" if len(orders) == 1 else f"their most recent order (they have {len(orders)} orders on file)"
        if self.hops == 6:
            chain = [cid, oid, prid, pol[0], add[0], add[2]]
            days = next(l for l in docs[add[2]].text.splitlines() if l.startswith("Claims window:")).split()[2]
            expected = f"{days} days"
            prompt = (f"A customer with the email address {email} wants to lodge a warranty claim on the product from "
                      f"{recent}. Their product's warranty policy has a regional addendum for the customer's region, and the "
                      f"addendum names the service centre that handles claims. How many days does that service centre allow "
                      f"for lodging a claim? Use the tools; finish by calling `answer` with the number of days and the ids of "
                      f"the documents that support it.")
        elif self.hops == 5:
            chain = [cid, oid, prid, pol[0], add[0]]
            expected = f"{add[1]} months"
            prompt = (f"A customer with the email address {email} is asking how long the warranty is on the product from "
                      f"{recent}. Warranty policies have regional addenda that override the base period; find the warranty "
                      f"period in months that applies in the customer's region. Use the tools; finish by calling `answer` "
                      f"with the period and the ids of the documents that support it.")
        elif self.hops == 4:
            chain = [cid, oid, prid, pol[0]]
            expected = f"{pol[1]} months"
            prompt = (f"A customer with the email address {email} is asking how long the warranty is on the product "
                      f"from their most recent order. Find the warranty period in months. Use the tools; "
                      f"finish by calling `answer` with the period and the ids of the documents that support it.")
        elif self.hops == 3:
            chain = [cid, oid, prid]
            expected = prod[1]
            prompt = (f"What is the product name on the most recent order placed by the customer with email {email}? "
                      f"Use the tools; finish by calling `answer` with the name and supporting document ids.")
        else:
            chain = [cid, oid]
            expected = date
            prompt = (f"What is the date of the most recent order placed by the customer with email {email}? "
                      f"Use the tools; finish by calling `answer` with the date (YYYY-MM-DD) and supporting document ids.")
        plan: list[dict[str, Any]] = [
            {"name": "search", "input": {"query": email}},
            {"name": "read", "input": {"doc_id": cid}},
            {"name": "note", "input": {"text": f"customer {cid} is {email}, region {region} ({cid})"}},
            {"name": "search", "input": {"query": f"{cid} order"}},
        ]
        # The oracle reads every order to pick the latest, as a careful agent would.
        for o in orders:
            plan.append({"name": "read", "input": {"doc_id": o[0]}})
        plan.append({"name": "note", "input": {"text": f"latest order {oid} dated {date} product {prid} ({oid})"}})
        if self.hops >= 3:
            plan.append({"name": "read", "input": {"doc_id": prid}})
            plan.append({"name": "note", "input": {"text": f"product {prid} name {prod[1]} policy {pol[0]} ({prid})"}})
        if self.hops >= 4:
            plan.append({"name": "read", "input": {"doc_id": pol[0]}})
        if self.hops >= 5:
            plan.append({"name": "note", "input": {"text": f"policy {pol[0]} base {pol[1]} months, addendum for {region} is {add[0]} ({pol[0]})"}})
            plan.append({"name": "read", "input": {"doc_id": add[0]}})
        if self.hops >= 6:
            plan.append({"name": "note", "input": {"text": f"addendum {add[0]} {add[1]} months in {region}, claims via {add[2]} ({add[0]})"}})
            plan.append({"name": "read", "input": {"doc_id": add[2]}})
        plan.append({"name": "answer", "input": {"answer": expected, "citations": chain}})
        return Task(
            task_id=f"records-h{self.hops}-s{self.seed}-{i:03d}",
            family=self.name,
            prompt=prompt,
            expected=normalise(expected),
            chain=chain,
            source_doc=chain[-1],
            seed=self.seed,
            mock_plan=plan,
            meta={"n_orders": len(orders), "n_docs": len(docs), "region": region, "hops": self.hops},
        )


def normalise(s: str) -> str:
    return " ".join(s.lower().replace(",", " ").split())


def grade(expected: str, answer: str | None) -> bool:
    """Lenient on form, strict on content. The expected value must appear in the
    answer, and an answer that hedges between several candidate values of the
    same kind is wrong. Works for the answer kinds this family produces: a
    period in months, a window in days, a date, a product name."""
    import re

    if answer is None:
        return False
    a, e = normalise(answer), normalise(expected)
    m = re.fullmatch(r"(\d+) (months|days)", e)
    if m and a == m.group(1):
        return True  # a bare figure for a "how many months/days" question is the value, not a hedge
    if e not in a:
        return False
    if m:
        stem = m.group(2)[:-1]  # "month" / "day"
        # Every figure in the expected unit, including hedges like "24 or 60 months".
        found = set(re.findall(rf"\b(\d+)\s*{stem}s?\b", a))
        found |= set(re.findall(rf"\b(\d+)\b(?=\s*(?:or|and|,|/)\s*\d+\s*{stem}s?\b)", a))
        return found == {m.group(1)}
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", e):
        found = set(re.findall(r"\b\d{4}-\d{2}-\d{2}\b", a))
        return found == {e}
    return True


def mock_hint(task: Task) -> str:
    return f"\n<mock-plan>{json.dumps(task.mock_plan)}</mock-plan>"
