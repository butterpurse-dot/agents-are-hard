# Handoff: shop (2026-03-02 17:40)

## State (verified)
- Branch `fix-checkout`, last commit `a1b2c3d`: the checkout total now includes tax (`npm test` passes, 212 tests).
- Deployed to staging; the order page loads and charges the test card once.

## In flight
- Pull request "Fix checkout tax": waiting on one review. Check it with `gh pr view fix-checkout`.

## NOT done / unproven
- Refunds still fail with "provider timeout". Not looked at yet.

## Next steps
1. Answer the review on the pull request.
2. Reproduce the refund timeout on staging and write a failing test first.

## Decisions / rules
- Never touch the payments table by hand (owner, 2026-02-28).
- Tax rules live in `config/tax.json`, not in code.

## How to resume
- Read this file, then `docs/checkout.md`. Run `npm test` before changing anything.

## RESUME PROMPT
```
Resume shop. Read the handoff project_shop_handoff_20260302.md first.
Verified state: checkout tax fix on staging, review pending, refunds broken.
First: answer the review, then reproduce the refund timeout.
Never touch the payments table by hand.
Previous chat: claude shop-checkout-fix
```
