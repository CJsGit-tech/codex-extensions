# Design for finding records

Start with a concrete question. Can an engineer find the most recent matching testbench, distinguish two similar versions, compare them and return to the right project? Substitute the user's task. When the familiar pattern makes recognition difficult, consider another way to identify the data. Choose by clarity, effort and risk of choosing the wrong item.

## Where should attention go?

Consider how records grow, change and differ. A first visit may need one way forward. Frequent visitors may rely on recency, a saved view, grouping or a visual comparison. Let identifying details carry the design. A small picker inside a larger task deserves its own navigation decision.

## What narrows the field?

- Start with the clues people actually have. Search what they remember, expose useful distinctions, and keep rare controls out of the main path. A filter with only one possible value may add nothing.
- Think through a concrete combination. Would two types mean either one? Must the date also match? Make the resulting scope predictable. Decide when immediate feedback helps and when applying a group of conditions together is easier.
- Show the effect of a change even when filters are closed. Let people relax one condition or clear the query. Distinguish an empty collection, no matches and an unavailable result.

## How do people move and return?

Consider pagination for addressable ranges, incremental loading for exploration, or another approach suited to the task. Avoid controls that lead nowhere. Show a useful sense of position and a trustworthy total only when known. A large collection may need a shortcut to distant records. A small one may fit in view.

Reason about the entire matching set before dividing it into views. Keep ordering predictable when values tie. After a change, choose a valid position and make it clear what moved. On return, recover useful context such as the query, order, page, scroll position and focus. Make selection across pages or hidden results unambiguous, especially before a bulk action.

## Try to lose your place

Use realistic sparse and dense data. Find a known record beyond the first view, combine conditions, get zero results, recover, open an item and return. Try a changed last page, similar names, narrow screens and keyboard navigation. Where relevant, check slow or failed updates and stale results. Compare expected identities and counts with what the interface actually shows. Keep the checks that expose meaningful risks for this experience.

Further reading — [Carbon filtering](https://carbondesignsystem.com/patterns/filtering/), [GOV.UK pagination](https://design-system.service.gov.uk/components/pagination/), [Taste Skill design process](https://www.tasteskill.dev/docs).
