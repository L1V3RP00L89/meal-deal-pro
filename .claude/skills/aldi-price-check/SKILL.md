---
name: aldi-price-check
description: Look up current Aldi UK prices for Meal Deal Pro foods and produce a paste-ready list for the Food Prices "Import prices" dialog. Use when the user says "refresh Aldi prices", "price check", "price the unpriced foods", or asks for Aldi prices for specific foods.
---

# Aldi price check

Produces a CSV the user pastes into **Food Prices → Import prices** (`/group/data/food-prices`). The
import only fills the editable rows; the user reviews and clicks "Save changes". Never write prices
to Mealie yourself, never ask for or use a login/API token.

Aldi UK blocks plain HTTP requests (Akamai 403). Do not try to evade that. Use Claude in Chrome,
which loads the pages normally. Load the Chrome tools with one ToolSearch call first.

## Steps

1. **Get the food list.**
   - If the user named foods, use those.
   - Otherwise open `http://localhost:3000/group/data/food-prices` (dev) or the production URL the
     user gives, in a new tab, and read the page text. The user must already be logged in; if the
     page shows a login screen, stop and ask them to log in. Use the foods with no price (turn on
     "Unpriced only" or read the rows with empty price fields).
2. **Search Aldi** for each food: `https://www.aldi.co.uk/results?q=<term>` with `get_page_text`,
   batching navigate + get_page_text pairs in `browser_batch` (about 5 foods per batch).
   - Search the plain ingredient ("plain flour", "caster sugar"), not the recipe wording.
   - Results list brand, name, pack size, `(£unit-price/size)` and price.
3. **Pick one product per food.** Prefer the staple, cheapest-per-unit own-brand item that is
   actually the ingredient (not a flavoured or prepared product). Say so when a choice is a guess
   (e.g. ambiguous names like "light sugar"), and list one alternative. If Aldi has no match, omit
   the food and say so. Ignore "Save x%" promotional prices unless nothing else exists; use the
   normal shelf price.
4. **Normalise units** to what the user's Units list contains. Aldi shows `KG`/`G`/`L`/`ML`/`Each`.
   Convert kg to g (0.5 KG → 500, g) and keep litres as litres unless the user's units use ml.
   The import matches unit names, plurals and abbreviations, so use common names: `g`, `ml`,
   `litre`, `each`. Lines whose unit isn't found are skipped and reported by the import dialog.
5. **Output** a single code block, one line per food, exactly: `food name, price in pounds, quantity, unit`
   (food name as it appears in Mealie). Follow it with a short list of guesses and no-matches.

## Notes

- Prices are a snapshot from the day of the check; mention the date.
- Tesco and Asda are out of scope until a per-store price table exists (see CLAUDE.md workflow:
  dev first, back up `mealie-data` before promoting to production).
- Close any browser tab you opened when finished.
