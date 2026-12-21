<template>
  <div>
    <BaseDialog
      v-model="importDialog"
      :title="$t('data-pages.food-prices.import')"
      :icon="$globals.icons.currencyGbp"
      can-confirm
      @confirm="applyImport"
    >
      <v-card-text>
        <p class="mb-2">
          {{ $t("data-pages.food-prices.import-help") }}
        </p>
        <v-textarea
          v-model="importText"
          rows="10"
          variant="outlined"
          placeholder="Plain flour, 0.70, 1500, g"
          class="font-monospace"
        />
      </v-card-text>
    </BaseDialog>

    <p class="text-medium-emphasis mb-4">
      {{ $t("data-pages.food-prices.description") }}
    </p>

    <v-card variant="outlined" class="mb-4">
      <v-card-text class="d-flex flex-wrap align-center ga-4">
        <v-text-field
          v-model="search"
          :prepend-inner-icon="$globals.icons.search"
          :label="$t('search.search')"
          density="compact"
          variant="outlined"
          hide-details
          clearable
          style="max-width: 320px"
        />
        <v-switch
          v-model="unpricedOnly"
          :label="$t('data-pages.food-prices.unpriced-only')"
          color="primary"
          density="compact"
          hide-details
        />
        <v-spacer />
        <v-btn
          v-if="aiEnabled"
          variant="outlined"
          color="primary"
          :loading="aiRunning"
          :disabled="aiRunning"
          @click="fillWithClaude"
        >
          {{ aiRunning
            ? $t("data-pages.ai-fill.working", { done: aiProgress.done, total: aiProgress.total })
            : $t("data-pages.ai-fill.button") }}
        </v-btn>
        <v-btn variant="outlined" @click="importDialog = true">
          {{ $t("data-pages.food-prices.import") }}
        </v-btn>
        <span class="text-medium-emphasis">
          {{ $t("data-pages.food-prices.priced-count", { priced: pricedCount, total: foods.length }) }}
        </span>
        <v-btn color="success" :disabled="!dirtyCount || hasInvalid" :loading="saving" @click="saveAll">
          {{ $t("data-pages.food-prices.save-changes", { count: dirtyCount }) }}
        </v-btn>
      </v-card-text>
    </v-card>

    <v-table density="compact" fixed-header>
      <thead>
        <tr>
          <th>{{ $t("general.name") }}</th>
          <th style="width: 160px">
            {{ $t("data-pages.food-prices.price-pounds") }}
          </th>
          <th style="width: 140px">
            {{ $t("data-pages.foods.price-unit-quantity") }}
          </th>
          <th style="width: 220px">
            {{ $t("data-pages.foods.price-unit") }}
          </th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in visibleRows" :key="row.food.id" :class="{ 'bg-surface-light': isDirty(row) }">
          <td>{{ row.food.name }}</td>
          <td>
            <v-text-field
              v-model="row.draft.price"
              type="number"
              min="0"
              step="0.01"
              prefix="£"
              density="compact"
              variant="underlined"
              hide-details
            />
          </td>
          <td>
            <v-text-field
              v-model="row.draft.quantity"
              type="number"
              min="0"
              density="compact"
              variant="underlined"
              hide-details
              :error="needsPriceDetails(row) && !row.draft.quantity"
            />
          </td>
          <td>
            <v-autocomplete
              v-model="row.draft.unitId"
              :items="unitOptions"
              item-title="text"
              item-value="value"
              density="compact"
              variant="underlined"
              hide-details
              clearable
              :error="needsPriceDetails(row) && !row.draft.unitId"
            />
          </td>
        </tr>
        <tr v-if="!visibleRows.length">
          <td colspan="4" class="text-center text-medium-emphasis py-6">
            {{ $t("data-pages.food-prices.no-results") }}
          </td>
        </tr>
      </tbody>
    </v-table>
  </div>
</template>

<script setup lang="ts">
import { useFoodStore, useUnitStore } from "~/composables/store";
import { useUserApi } from "~/composables/api";
import { alert } from "~/composables/use-toast";
import { useFoodAIFill } from "~/composables/use-food-ai-fill";
import type { FoodPriceSuggestion, IngredientFood } from "~/lib/api/types/recipe";

interface PriceDraft {
  price: string | number | null;
  quantity: string | number | null;
  unitId: string | null;
}

interface PriceRow {
  food: IngredientFood;
  original: PriceDraft;
  draft: PriceDraft;
}

const foodStore = useFoodStore();
const unitStore = useUnitStore();
const api = useUserApi();
const i18n = useI18n();

const search = ref("");
const unpricedOnly = ref(false);
const saving = ref(false);
const rows = ref<PriceRow[]>([]);

const foods = computed(() => foodStore.store.value);
const unitOptions = computed(() => unitStore.store.value.map(unit => ({ text: unit.name, value: unit.id })));

function toDraft(food: IngredientFood): PriceDraft {
  return {
    price: food.pricePence == null ? null : (food.pricePence / 100).toFixed(2),
    quantity: food.priceUnitQuantity ?? null,
    unitId: food.priceUnitId ?? null,
  };
}

function buildRows() {
  rows.value = [...foods.value]
    .sort((a, b) => a.name.localeCompare(b.name))
    .map((food) => {
      const draft = toDraft(food);
      return { food, original: { ...draft }, draft };
    });
}

onMounted(async () => {
  await Promise.all([foodStore.actions.refresh(), unitStore.actions.refresh()]);
  buildRows();
});

function isBlank(value: string | number | null): boolean {
  return value === null || value === undefined || value === "";
}

function isDirty(row: PriceRow): boolean {
  return (
    String(row.draft.price ?? "") !== String(row.original.price ?? "")
    || String(row.draft.quantity ?? "") !== String(row.original.quantity ?? "")
    || (row.draft.unitId ?? null) !== (row.original.unitId ?? null)
  );
}

// a price needs a quantity and unit to mean anything (mirrors the backend validation)
function needsPriceDetails(row: PriceRow): boolean {
  return !isBlank(row.draft.price);
}

function isInvalid(row: PriceRow): boolean {
  if (isBlank(row.draft.price)) {
    return false;
  }
  return Number(row.draft.price) < 0 || !Number(row.draft.quantity) || !row.draft.unitId;
}

const visibleRows = computed(() => {
  const term = (search.value || "").trim().toLowerCase();
  return rows.value.filter((row) => {
    if (unpricedOnly.value && !isBlank(row.original.price) && !isDirty(row)) {
      return false;
    }
    return !term || row.food.name.toLowerCase().includes(term);
  });
});

const dirtyRows = computed(() => rows.value.filter(isDirty));
const dirtyCount = computed(() => dirtyRows.value.length);
const hasInvalid = computed(() => dirtyRows.value.some(isInvalid));
const pricedCount = computed(() => rows.value.filter(row => !isBlank(row.original.price)).length);

// ============================================================
// Import: "food, price in pounds, quantity, unit" per line. Fills the editable rows only; nothing
// is saved until "Save changes", so suggestions (e.g. scraped from a supermarket) can be reviewed.
const importDialog = ref(false);
const importText = ref("");

// ============================================================
// Fill with Claude: asks Claude (searching Aldi UK) for the unpriced foods, then drops the answer
// into the import dialog as CSV (notes as "#" comment lines) so it is reviewed before anything is
// applied, and applied rows still need "Save changes".
const { aiEnabled, running: aiRunning, progress: aiProgress, fill } = useFoodAIFill();

async function fillWithClaude() {
  const targets = visibleRows.value.filter(row => isBlank(row.draft.price));
  if (!targets.length) {
    alert.info(i18n.t("data-pages.ai-fill.nothing-to-fill"));
    return;
  }
  const result = await fill<FoodPriceSuggestion>(targets.map(row => row.food.id), ids => api.foods.aiFillPrices(ids));

  const lines: string[] = [];
  for (const item of result.suggestions) {
    const note = [item.product, item.note].filter(Boolean).join(" - ");
    if (item.foodName.includes(",")) {
      lines.push(`# skipped (comma in food name): ${item.foodName}`);
      continue;
    }
    lines.push(`${item.foodName}, ${Number(item.pricePounds).toFixed(2)}, ${item.quantity}, ${item.unit}`);
    if (note) lines.push(`# ${item.foodName}: ${note}`);
  }
  for (const name of result.notFound) {
    lines.push(`# no Aldi match: ${name}`);
  }
  if (result.skipped) {
    lines.push(`# ${result.skipped} more food(s) not checked - run again`);
  }
  if (lines.length) {
    importText.value = lines.join("\n");
    importDialog.value = true;
  }
}

function normalise(value: string | null | undefined): string {
  return (value || "").trim().toLowerCase();
}

function findUnitId(name: string): string | null {
  const key = normalise(name);
  const unit = unitStore.store.value.find(candidate =>
    [candidate.name, candidate.pluralName, candidate.abbreviation, candidate.pluralAbbreviation]
      .some(label => normalise(label) === key),
  );
  return unit?.id ?? null;
}

function applyImport() {
  const problems: string[] = [];
  let applied = 0;

  for (const line of importText.value.split("\n")) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) {
      continue;
    }
    const [foodName, price, quantity, unitName] = trimmed.split(",").map(part => part.trim());
    const row = rows.value.find(candidate =>
      [candidate.food.name, candidate.food.pluralName].some(label => normalise(label) === normalise(foodName)),
    );
    const unitId = findUnitId(unitName);
    if (!row) {
      problems.push(`${foodName}: no such food`);
    }
    else if (!unitId || !Number(price) || !Number(quantity)) {
      problems.push(`${foodName}: check price, quantity and unit "${unitName}"`);
    }
    else {
      row.draft.price = Number(price).toFixed(2);
      row.draft.quantity = Number(quantity);
      row.draft.unitId = unitId;
      applied += 1;
    }
  }

  importDialog.value = false;
  importText.value = "";
  if (applied) {
    alert.success(i18n.t("data-pages.food-prices.import-applied", { count: applied }));
  }
  if (problems.length) {
    alert.error(i18n.t("data-pages.food-prices.import-problems", { problems: problems.join("; ") }));
  }
}

async function saveAll() {
  saving.value = true;
  let failed = 0;
  for (const row of dirtyRows.value) {
    const priced = !isBlank(row.draft.price);
    // call the API directly so the store is refreshed once at the end, not once per row
    const { data } = await api.foods.updateOne(row.food.id, {
      ...row.food,
      pricePence: priced ? Math.round(Number(row.draft.price) * 100) : null,
      priceUnitQuantity: priced ? Number(row.draft.quantity) : null,
      priceUnitId: priced ? row.draft.unitId : null,
    });
    if (data) {
      row.original = { ...row.draft };
    }
    else {
      failed += 1;
    }
  }
  await foodStore.actions.refresh();
  saving.value = false;

  if (failed) {
    alert.error(i18n.t("data-pages.food-prices.save-failed", { count: failed }));
  }
  else {
    alert.success(i18n.t("data-pages.food-prices.saved"));
  }
}
</script>
