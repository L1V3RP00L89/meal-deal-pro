---
name: aldi-price-check
description: Look up current Aldi UK prices and nutrition for Meal Deal Pro foods and produce paste-ready lists for the Food Prices "Import prices" and Food Nutrition "Import nutrition" dialogs. Use when the user says "refresh Aldi prices", "price check", "price the unpriced foods", "get nutrition for my foods", "nutrition check", or asks for Aldi prices or nutrition for specific foods.
---

# Aldi price and nutrition check

Two modes, same lookup. **Prices** (below) and **Nutrition** (further down). If the user asks for
both, do the search once and produce both lists.

## Prices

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
- Nutrition values are the snapshot on Aldi's site today; recipes recompute from them, so a later
  reformulation only changes numbers after the user re-imports.

## Nutrition

Produces a CSV the user pastes into **Food Nutrition → Import nutrition**
(`/group/data/food-nutrition`). Same rules as prices: the import only fills the editable rows, the
user reviews and clicks "Save changes", and you never write to Mealie yourself or use a login/token.

1. **Get the food list.** If the user named foods, use those. Otherwise open
   `http://localhost:3000/group/data/food-nutrition` (or the production URL they give) in a new tab,
   turn on "Missing nutrition only" and read the food names. If it shows a login screen, stop and ask
   them to log in.
2. **Find the product.** Search `https://www.aldi.co.uk/results?q=<term>` as in the price steps and
   pick the product the same way (plain ingredient, own-brand staple). Get its product link with
   `javascript_tool`:
   `[...document.querySelectorAll('a')].filter(a => /<name>/i.test(a.textContent)).map(a => a.href)`
   and navigate to it. If you already chose the product during a price check, reuse it.
3. **Read the nutrition table.** The product page hides it in a collapsed "Nutritional Information"
   section, and `get_page_text` does not return it. Use `find` for the "Nutritional Information"
   button, click it by `ref`, then read the table with `javascript_tool`:
   `[...document.querySelectorAll('table')].map(t => t.innerText.replace(/\s+/g, ' '))`.
   It gives "Average Nutritional Information per 100 g" with Energy kcal, Fat, Saturates, Sugars,
   Fibre, Protein, Salt and Carbohydrate. Batch the navigate, click and read steps for several
   foods in one `browser_batch`.
4. **Fall back for foods Aldi doesn't sell or list** (eggs by weight, fresh produce without a
   table, spices): use typical values from a reliable published source you can name (McCance and
   Widdowson / UK CoFID, or USDA FoodData Central) and say which foods came from there. Never make
   up numbers; if you have no source, omit the food and say so.
5. **Output** a single code block, one line per food, exactly:
   `food name, kcal, protein, carbs, fat, fibre, sugar, salt, grams per cup, grams per piece`
   - All values are per 100 g, in grams except kcal. Use the kcal figure, not kJ.
   - Salt keeps Aldi's unit and gets it appended: `0.01g`. The import converts grams to mg.
   - Leave a cell empty (or `-`) when unknown, for example fibre on a product that doesn't list it.
     Empty cells leave the existing value alone.
   - **Grams per cup / per piece** are not on Aldi pages. Leave them empty unless the user's recipes
     need them; the recipe nutrition card cannot count a "cup of flour" or "1 egg" without them. List
     the foods that are used with cups or counts and still lack them, with a typical figure you can
     source (e.g. plain flour about 125 g per US cup, a large egg about 50 g edible) in the notes, and
     let the user decide whether to type them in.
6. **Notes after the block:** the foods taken from a fallback source, products chosen by guess, foods
   with no match, and any liquid where Aldi gives per 100 ml (the import treats ml as g, which is
   close for milk and water but not for oils or syrups; say so).

Example output:

```
Plain flour, 381, 9.1, 80.9, 1.4, 4, 0.6, 0g, ,
Dark brown sugar, 380, 0.1, 98, 0, 0, 97, 0.07g, ,
```
