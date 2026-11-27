# Shift handoff tracker

A supervisor needs to see what the next shift must pick up. Each list item records one handoff and its next action.

1. In Microsoft Lists on your SharePoint site, create a list from [handoffs.csv](handoffs.csv). Use the first column as the title. Keep the other columns as text for the initial import.
2. Create a view called **Open handoffs**. Filter Status to exclude Closed, group by Owner, and show Title, Asset, Priority, and NextAction. Save the view.
3. Open **Verify pressure reading**, update NextAction with the follow-up, then change Status to Closed and save. Refresh the view. Only **Reconcile parts bin** should remain. The original item is still accessible in All items.

For an interview, demonstrate a shift change by editing the owner and next action. Explain why keeping closed records is useful for tracing a repair. All rows are fictional.
