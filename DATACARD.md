# Data card: SellerBench v1

This card follows the questions of *Datasheets for Datasets* (Gebru et al.). It covers what this release holds. The
paper covers the real-store splits, which we never release.

## Motivation

**Why it exists.** AI agents are starting to do an online store's back-office work: closing the month, reconciling
payouts, answering support tickets from the order history. A store's records often say things that did not happen.
An order shows as paid when a staff member typed in a payment to send a free replacement. A parcel shows as fulfilled
when no carrier ever scanned it. A refund record exists for money that never reached the customer. A model can write
correct SQL and still give the wrong number because it trusted the wrong record. The benchmark measures whether an
agent gets the exact answer from raw records.

**Who made it.** Mate Labs, at Checkmate Intelligence Inc. (Mate), which funded the work.

## Composition

**What a task is.** One store's exported records, a question in plain English that states the business rules, and an
exact answer with several fields. A task is solved only if every field is right.

**Splits.**

| Split | In this release | Keys |
|---|---|---|
| Dev | Questions, store records, keys, meta and a solution note per task | Public |
| Preview | Questions, store records and keys: the synthetic benchmark we shared privately with AI lab teams before V1, and the paper's synthetic reference | Public |
| Hidden test | Nothing: questions, store records, keys and seeds stay private | Private. Mate runs submitted models and returns aggregate scores only |
| Real-store | Nothing | Private. Mate runs submitted models in the same harness |

**A store's records.** Each store is one invented online store with orders from 15 April 2026, exported at one moment
around 1 December 2026. The records are CSV tables shaped like an ecommerce platform's order export: orders,
line items, discount applications and allocations, line and order tax lines, shipping lines, fulfillments, refunds, payment transactions, and the card processor's payouts, balance
transactions and disputes. A README.md in each store describes every column. Timestamps are in UTC. Ids are export
ids. Each dev store ships as `<store>.zip` (the order export). The stores behind the payout, dispute and fee tasks also
ship `<store>_payments.zip`: the same order tables plus the processor's payouts, balance transactions and disputes,
which an order export does not hold.

**The preview.** `preview/` holds 150 tasks on 16 synthetic stores from an earlier version of the simulator, with their
questions, records and keys, but no meta or solution notes. The paper compares agents on its 96 tasks in the six
families the real stores share (`monthly_close`, `sales_tax`, `ship_speed`, `new_vs_returning`, `refunds_scorecard`,
`welcome_codes`). The released generator does not rebuild the preview's stores.

**Counts.**

<!-- release:counts -->
The release build writes these counts from the release's own files.

| Family | Track | Dev tasks | Natural draws | Controls | Answer fields |
|---|---|---|---|---|---|
| `card_approvals` | Finance | 9 | 3 | 1 | 36 |
| `disputes_quarter` | Finance | 40 | 11 | 0 | 280 |
| `effective_fee_rate` | Finance | 41 | 6 | 0 | 164 |
| `monthly_close` | Finance | 41 | 14 | 0 | 287 |
| `payout_reconciliation` | Finance | 41 | 10 | 0 | 246 |
| `refunds_scorecard` | Finance | 41 | 10 | 0 | 246 |
| `sales_tax` | Finance | 41 | 9 | 10 | 358 |
| `sale_review` | Operations | 41 | 5 | 1 | 412 |
| `ship_speed` | Operations | 41 | 5 | 0 | 123 |
| `new_vs_returning` | Customers and growth | 41 | 9 | 0 | 205 |
| `welcome_codes` | Customers and growth | 41 | 9 | 1 | 328 |
| `support_a` | Support | 41 | 41 | 0 | 673 |
| `support_b` | Support | 41 | 41 | 0 | 680 |
| All | | 500 | 173 | 13 | 4,038 |

Answer field types: money 2,506, int 835, string 451, percent 246.

Dev stores: 41 (seeds 1001–1041). Countries: CA 1, US 40. Currencies: CAD 1, USD 40. Verticals: apparel 2, baby 2, candles 2, coffee 2, fitness 2, footwear 2, garden 2, haircare 2, home_textiles 2, jewelry 2, kitchen 2, outdoor 3, pet 3, skincare 3, stationery 3, supplements 3, tea 2, toys 2.
Orders processed from 2026-04-15 to 2026-12-02.

| Table | Rows across dev stores |
|---|---|
| `balance_transactions.csv` | 659,642 |
| `discount_applications.csv` | 639,652 |
| `disputes.csv` | 2,858 |
| `fulfillments.csv` | 919,444 |
| `line_discount_allocations.csv` | 1,189,339 |
| `line_items.csv` | 1,563,181 |
| `line_tax_lines.csv` | 1,886,215 |
| `order_tax_lines.csv` | 1,027,456 |
| `orders.csv` | 833,152 |
| `payouts.csv` | 3,981 |
| `refunds.csv` | 57,365 |
| `shipping_lines.csv` | 811,058 |
| `transactions.csv` | 1,264,563 |
| All tables | 10,857,906 |
<!-- /release:counts -->

**Labels.** The simulator computes each key from its record of what really happened in the store, under the rules the
question states. No annotator labels a synthetic task. Where a question allows a second defensible reading, the key
accepts it too: `also_accept` for a reading that touches one field, and `readings` for one that moves several fields
together, which passes only as a whole.

**What is withheld.** The hidden test split in full (questions, store records, keys and seeds), the real-store
splits, and the salts behind the commitments in `commitments/`.

**Personal data.** None. Every store, product, customer, order, note and support ticket is generated. The records
hold no names, emails, phone numbers, street addresses or card numbers. Addresses appear only as country and state or
province codes. Names inside generated notes and tickets are invented, and so are vendor names and app ids. Carrier,
payment-gateway, marketplace and platform names (for example UPS, PayPal, Klarna, Faire or `shopify_payments`) are real
company names used as field values; they describe no real shipment, payment or order. No real merchant, brand or
customer appears.

## How the simulator generates records

`generator/build21.py` builds a split from a list of seeds. Each seed makes one store (a "world"):

1. **The store.** The seed picks a vertical and its catalog, a country (the US, or for about one store in forty
   Canada), a time zone, a currency, how the store captures card payments, whether it runs a returns portal and keeps a
   return fee, whether it moved from another platform and imported its old orders, and the moment of the export. It
   also picks the store's own surface: its order-name format, hours, carriers and transit times, status habits, tags,
   discount and shipping titles, and the words staff use in notes.
2. **Calibration.** The store draws its rates from per-store distributions measured on real stores with at least 100
   orders in October 2026, with the held-out real stores left out: basket size, catalog size, notes, tags, refunds,
   cancellations, edits, test orders, gift cards, discount codes, currencies, shipping abroad, order sources,
   fulfillment speed, and the rate of every mechanism below. `generator/real_rates.json` holds only those
   distributions' 1st to 99th percentiles and fitted parameters: no store-level value, id or name. Quantities no real
   measure pins down keep a design value.
3. **The events.** Day by day, customers arrive and order: carts from the catalog, discount codes, tax by state or
   province, shipping, card approvals and captures, other gateways, fulfillments and carrier scans, cancellations,
   returns, exchanges, refunds, disputes, and the processor's payouts. Some orders ship abroad and are shown to the
   customer in another currency.
4. **Truth beside records.** For every order the simulator keeps what really happened (money collected, parcels that
   left, refunds that reached the customer) next to what the platform's records show.
5. **Mechanisms.** The simulator plants records that say something that did not happen. Each one has a name:

   | Mechanism | What a careless reading believes |
   |---|---|
   | `typed_payment` | A payment typed in by staff, often to mark a free replacement as paid, is money from the customer |
   | `failed_refund` | A refund record means the money went back, even when the refund failed |
   | `swap` | An exchange for another item is a refund |
   | `addon` | An item added after checkout was paid for, even when its charge was declined or never collected |
   | `unscanned` | A shipping label means the parcel left, even when no carrier ever scanned it |
   | `false_fulfillment` | A fulfillment marked shipped means the parcel left |
   | `set_pieces` | Each component line of a set is a separate sale |
   | `imported` | An imported order's import date is its order date |
   | `store_time` | Dates in UTC are the store's own dates |
   | `failed_payout` | A payout the bank rejected landed on its due date |
   | `payout_sent` | Payouts are dated by the day they were sent, and their summary columns are the month's card activity |
   | `payout_month` | The card sales inside a month's payouts are that month's own orders |
   | `dispute_fee` | Disputes cost only the disputed amounts, without the dispute fees |
   | `order_date` | Card charges are dated by the day the order was placed |
   | `cancel_refund` | An order counts as cancelled only when it carries the cancel flag |
   | `test_flag` | An order is a test only when it carries the test flag |
   | `kept_refund` | Every product refunded after it was sent came back, whatever the refund's note says |
   | `return_status` | Products count as returned only on orders whose return status shows a return |
   | `shop_cash` | Shop Cash put back on a refund is store credit |
   | `no_feed` | A parcel with no tracking event never left, whatever its carrier |
   | `paid_status` | An order is paid when its payment status says paid (or partly paid or refunded) |
   | `approval_status` | An order that shows Authorized has not been charged |
   | `shipping_basis` | Shipping charged is the order's shipping summary column, before shipping discounts |
   | `order_count` | A customer is returning when their order-count column says so |

6. **Questions and keys.** Each task family asks one kind of question (a month's sales summary, sales tax by state,
   shipping speed, new versus returning customers, discount codes, refunds, card approvals, a sale's results, payout
   reconciliation, disputes, fee rates, a support queue) about a period drawn from the store's history. The family
   computes the key from the truth.
7. **Draws.** Outside the support queues, about one task in five is a *natural draw*: its period is drawn once. The
   other tasks are *adversarial draws*: the period is drawn again, up to six draws in all, while a reading that
   believes every record would still pass. Support queues are drawn once. A task that a reading that trusts every
   record still gets right is a *control*: a natural draw with no mechanism that moves its answer, or an adversarial
   draw whose six draws found none. `key/meta.json` records the draw, that reading's answer, whether the task is a
   control, and the mechanisms that move its answer.
8. **Solution notes.** `SOLUTION.md` gives the answer, the fields each mechanism moves (the true value, and the value
   if the mechanism is believed) and up to twelve orders in the store that carry it.
9. **Export.** The store's records are written as they stood at the export moment.

The generator uses only the Python standard library. The same seed gives the same files, byte for byte, on every
platform and Python version we have tested: macOS with Python 3.11, 3.13 and 3.14, and Linux with Python 3.13.
`scripts/release_checks.py regenerate` rebuilds released stores and compares them with the release, and CI rebuilds
one dev store on Linux with Python 3.11 to 3.14 on every push.

## Uses

**Intended.**

- Evaluating agents that analyse commerce records. Report dev scores as development numbers and hidden-test or
  real-store scores as held-out numbers.
- Error analysis: the meta and solution notes say which mechanism a wrong answer fell for.
- Generating fresh synthetic stores with new seeds, for development or for training environments. A model trained on
  generated stores has seen the dev split's distribution: its dev score is not a held-out number.

**Not intended.**

- Estimating how often these mechanisms occur in real stores. Adversarial draws plant them on purpose.
- Claims about performance on real stores from synthetic scores alone. The paper reports the gap between the two.
- Tax, accounting or legal advice. Tax rates and rules are plausible inventions.

## Limits

- **Synthetic records are regular.** The simulator's habits are more consistent than real staff and apps. A model can
  learn them, and agents that solve synthetic stores can still fail real ones.
- **Traps are over-represented.** Most tasks are drawn so that trusting the records gives a wrong answer, so traps
  are more frequent here than in a month picked at random.
- **Scope.** US and Canadian stores. Sales summaries, tax, refunds, card approvals, fulfillment, customers, discount
  codes, support, payouts, fees and disputes. No inventory valuation, general ledger, payroll or marketplace
  settlements.
- **Templates.** Each family's questions come from a few templates, and a split holds many tasks per family.
- **Keys follow the stated rules.** A question can still allow a reading we did not foresee. Please file a key
  dispute.
- **The hidden test split is fully private.** The generator is public and uses Python's `random`, which is not a
  cryptographic generator: enough records from one store could in principle reveal the generator's state, and with
  it the store's truth and keys. So we publish neither the test split's records nor its seeds, and its stores and
  tasks have opaque names.

## Distribution

GitHub: https://github.com/MateFrontier/sellerbench. Questions, records, keys and notes are under the
SellerBench Evaluation Licence (evaluation, benchmarking and research use; model training requires a written
licence from Mate); a 50-task sample (`sample/`) is CC BY 4.0; code is under MIT. `SHA256SUMS` lists a checksum for every file.

## Maintenance

Mate Labs maintains the benchmark. Key disputes go to the issue tracker, private reports to SECURITY.md, and every
change to tasks, keys, records, grader or harness to CHANGELOG.md. Versions follow the rules in CONTRIBUTING.md.
Hidden test keys never change after their commitment is published; a wrong one voids its task.
