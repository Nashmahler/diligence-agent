# How a tax credit transfer deal moves, and where time leaks

This is a working map of a clean energy tax credit transfer (Section 6418) from first contact to close. A project owner (seller) sells credits to a corporate buyer for cash. It is built from public practitioner guidance, not from inside any company, so every "leak" below is a hypothesis to confirm with the people who run these deals.

## The stages

| # | Stage | What happens | Who is waiting on whom |
|---|---|---|---|
| 1 | Intake | Seller brings a project: technology, credit type (ITC or PTC), estimated credit amount, timing. | Deal team waits on basic project facts. |
| 2 | Pricing and matching | Team prices the credits and finds buyers whose tax capacity, timing and risk appetite fit. | Seller waits on a buyer. |
| 3 | Term sheet | Price per dollar of credit, amount, timing, who carries which risk. | Both sides negotiate. |
| 4 | **Diligence** | Buyer's team reviews the project's documents against a checklist: IRS registration, proof the project exists, cost basis, wage and apprenticeship records, bonus credit support, key dates, foreign-entity checks, recapture risk. | **Buyer waits on seller's documents. Deal team chases, reads, re-chases.** |
| 5 | Risk cover | Tax credit insurance and/or indemnity sized to what diligence found. | Insurer waits on diligence output. |
| 6 | Purchase agreement | Final contract (the transfer agreement) negotiated and signed. | Lawyers wait on diligence and insurance. |
| 7 | Close and payment | Buyer pays; transfer election statement prepared. | Everyone waits on the last open item. |
| 8 | After close | Registration number goes on both tax returns; recapture risk monitored for ITCs. | Ongoing. |

## Where time likely leaks: stage 4

Diligence is the step most likely to slow throughput:

- **Stages 5, 6 and 7 can't finish until diligence does.** Insurance is priced on what diligence found, and the contract reflects it.
- **Documents arrive in pieces.** A missing wage record or an unsigned cost audit stalls the deal, and someone has to notice, ask, and follow up.
- **Reading is slow and repetitive.** The same facts (credit amount, registration number, placed-in-service date) get pulled out of long documents for every deal.
- **Mistakes are expensive.** The buyer steps into the seller's shoes for the credit, so an error on a date or a bonus credit becomes the buyer's problem.

## Redesign before automating

Before any code, three changes that would help on their own:

1. **One checklist, one owner per item.** Every document has a named owner on the seller side and a due date, so "who are we waiting on" is never a question.
2. **A standard intake folder.** Sellers upload into fixed slots (registration, cost audit, wage records...) instead of emailing attachments.
3. **A weekly open-items view** that the deal team, seller and buyer all see.

## What the agent then automates

- Reads each uploaded document and pulls the key facts, **quoting the document word for word**. Anything it can't quote goes to a person.
- Checks the folder against the checklist; code (not the model) decides what is missing, expired or inconsistent.
- Drafts the status note and the follow-up asks for the deal team to approve before anything is written to the CRM.
- Measures time in each stage so the team can see whether diligence actually got faster.

## Sources

- Norton Rose Fulbright, Foss & Company and Aon, *Transferable Tax Credit Due Diligence Checklist* (2024)
- IRS, *Elective pay and transferability FAQs: Transferability*
- The Tax Adviser, *Sale of clean energy credits: Traps for the unwary* (2024)
- Paul Hastings, *One Big Beautiful Bill Act signed into law* (July 2025), on the new foreign-entity restrictions
