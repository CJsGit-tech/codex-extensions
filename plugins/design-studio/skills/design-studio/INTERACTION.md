# Choose the response

Start with the smallest change that makes the outcome clear. Compare alternatives in context.

- **Explain.** Use a tooltip for optional hints on focus or hover with a touch equivalent. Keep essential instructions visible. Use a popover for interactive details.
- **Choose.** Show a few frequent alternatives as radios or a segmented control. Search a long list with a combobox. Use checkboxes for independent choices.
- **Edit.** Change one value inline. Expand a row or open a nonmodal drawer to compare details with the original. On a phone, try a sheet or dedicated view. Restore focus and position on return.
- **Confirm.** For a frequent reversible removal, offer real Undo with an accessible recovery path. Use a local confirmation for a small consequential choice. Reserve a [modal](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) for a decision that must block progress. Name the consequence and provide a safe exit.
- **Report.** A changed control may suffice. Use a [toast](https://www.radix-ui.com/primitives/docs/components/toast) for brief secondary feedback. Keep unresolved issues visible near the field or in a persistent alert. Avoid announcing success twice.

For delayed actions, distinguish pending from committed. Prevent duplicate submissions. Show progress when measurable. Preserve input on failure and provide retry. For an unknown outcome, reconcile before repeating a consequential action. Include keyboard and touch alternatives to gestures.
