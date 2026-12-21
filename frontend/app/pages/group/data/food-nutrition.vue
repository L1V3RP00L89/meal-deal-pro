<template>
  <div>
    <BaseDialog
      v-model="importDialog"
      :title="$t('data-pages.food-nutrition.import')"
      :icon="$globals.icons.nutrition"
      can-confirm
      @confirm="applyImport"
    >
      <v-card-text>
        <p class="mb-2">
          {{ $t("data-pages.food-nutrition.import-help") }}
        </p>
        <v-textarea
          v-model="importText"
          rows="10"
          variant="outlined"
          placeholder="Plain flour, 364, 10.3, 76.3, 1.0, 2.7, 0.3, 0.01g, 125,"
          class="font-monospace"
        />
      </v-card-text>
    </BaseDialog>

    <p class="text-medium-emphasis mb-4">
      {{ $t("data-pages.food-nutrition.description") }}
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
          v-model="missingOnly"
          :label="$t('data-pages.food-nutrition.missing-only')"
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
          {{ $t("data-pages.food-nutrition.import") }}
        </v-btn>
        <span class="text-medium-emphasis">
          {{ $t("data-pages.food-nutrition.with-count", { count: completeCount, total: foods.length }) }}
        </span>
        <v-btn color="success" :disabled="!dirtyCount || hasInvalid" :loading="saving" @click="saveAll">
          {{ $t("data-pages.food-nutrition.save-changes", { count: dirtyCount }) }}
        </v-btn>
      </v-card-text>
    </v-card>

    <v-table density="compact" fixed-header>
      <thead>
        <tr>
          <th style="min-width: 160px">
            {{ $t("general.name") }}
          </th>
          <th v-for="field in FIELDS" :key="field.key" style="min-width: 96px">
            {{ $t(`data-pages.food-nutrition.${field.label}`) }}
          </th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in visibleRows" :key="row.food.id" :class="{ 'bg-surface-light': isDirty(row) }">
          <td>{{ row.food.name }}</td>
          <td v-for="field in FIELDS" :key="field.key">
            <v-text-field
              v-model="row.draft[field.key]"
              type="number"
              min="0"
              step="any"
              density="compact"
              variant="underlined"
              hide-details
              :error="isFieldInvalid(row.draft[field.key])"
            />
          </td>
        </tr>
        <tr v-if="!visibleRows.length">
          <td :colspan="FIELDS.length + 1" class="text-center text-medium-emphasis py-6">
            {{ $t("data-pages.food-nutrition.no-results") }}
          </td>
        </tr>
      </tbody>
    </v-table>
  </div>
</template>

<script setup lang="ts">
import { useFoodStore } from "~/composables/store";
import { useUserApi } from "~/composables/api";
import { alert } from "~/composables/use-toast";
import { useFoodAIFill } from "~/composables/use-food-ai-fill";
import type { FoodNutritionSuggestion, IngredientFood } from "~/lib/api/types/recipe";

// Order here is the column order in the table and in the import format.
const FIELDS = [
  { key: "caloriesPer100g", label: "calories" },
  { key: "proteinGPer100g", label: "protein" },
  { key: "carbsGPer100g", label: "carbs" },
  { key: "fatGPer100g", label: "fat" },
  { key: "fiberGPer100g", label: "fiber" },
  { key: "sugarGPer100g", label: "sugar" },
  { key: "saltMgPer100g", label: "salt" },
  { key: "gramsPerCup", label: "grams-per-cup" },
  { key: "gramsPerPiece", label: "grams-per-piece" },
] as const;

type FieldKey = typeof FIELDS[number]["key"];
type NutritionDraft = Record<FieldKey, string | number | null>;

interface NutritionRow {
  food: IngredientFood;
  original: NutritionDraft;
  draft: NutritionDraft;
}

const foodStore = useFoodStore();
const api = useUserApi();
const i18n = useI18n();

const search = ref("");
const missingOnly = ref(false);
const saving = ref(false);
const rows = ref<NutritionRow[]>([]);

const foods = computed(() => foodStore.store.value);

function toDraft(food: IngredientFood): NutritionDraft {
  const draft = {} as NutritionDraft;
  for (const field of FIELDS) {
    draft[field.key] = food[field.key] ?? null;
  }
  return draft;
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
  await foodStore.actions.refresh();
  buildRows();
});

function isBlank(value: string | number | null | undefined): boolean {
  return value === null || value === undefined || value === "";
}

function isFieldInvalid(value: string | number | null): boolean {
  return !isBlank(value) && !(Number(value) >= 0);
}

function isDirty(row: NutritionRow): boolean {
  return FIELDS.some(field => String(row.draft[field.key] ?? "") !== String(row.original[field.key] ?? ""));
}

function isInvalid(row: NutritionRow): boolean {
  return FIELDS.some(field => isFieldInvalid(row.draft[field.key]));
}

// a food counts as having nutrition once its calories are set
function hasNutrition(row: NutritionRow): boolean {
  return !isBlank(row.original.caloriesPer100g);
}

const visibleRows = computed(() => {
  const term = (search.value || "").trim().toLowerCase();
  return rows.value.filter((row) => {
    if (missingOnly.value && hasNutrition(row) && !isDirty(row)) {
      return false;
    }
    return !term || row.food.name.toLowerCase().includes(term);
  });
});

const dirtyRows = computed(() => rows.value.filter(isDirty));
const dirtyCount = computed(() => dirtyRows.value.length);
const hasInvalid = computed(() => dirtyRows.value.some(isInvalid));
const completeCount = computed(() => rows.value.filter(hasNutrition).length);

// ============================================================
// Import: "food, kcal, protein, carbs, fat, fibre, sugar, salt, g per cup, g per piece" per line,
// all per 100 g. Fills the editable rows only; nothing is saved until "Save changes", so
// suggestions (e.g. scraped from a supermarket) can be reviewed first. Empty cells and "-" are
// skipped, leaving the existing value alone.
const importDialog = ref(false);
const importText = ref("");

// ============================================================
// Fill with Claude: asks Claude for per-100g nutrition of the foods missing it, then drops the
// answer into the import dialog as CSV (sources/notes as "#" comment lines) for review before it
// is applied; applied rows still need "Save changes".
const { aiEnabled, running: aiRunning, progress: aiProgress, fill } = useFoodAIFill();

function cell(value: number | null | undefined): string {
  return value === null || value === undefined ? "" : String(value);
}

async function fillWithClaude() {
  const targets = visibleRows.value.filter(row => !hasNutrition(row));
  if (!targets.length) {
    alert.info(i18n.t("data-pages.ai-fill.nothing-to-fill"));
    return;
  }
  const result = await fill<FoodNutritionSuggestion>(
    targets.map(row => row.food.id),
    ids => api.foods.aiFillNutrition(ids),
  );

  const lines: string[] = [];
  for (const item of result.suggestions) {
    if (item.foodName.includes(",")) {
      lines.push(`# skipped (comma in food name): ${item.foodName}`);
      continue;
    }
    const salt = item.saltG === null || item.saltG === undefined ? "" : `${item.saltG}g`;
    lines.push([
      item.foodName,
      cell(item.caloriesKcal),
      cell(item.proteinG),
      cell(item.carbsG),
      cell(item.fatG),
      cell(item.fiberG),
      cell(item.sugarG),
      salt,
      cell(item.gramsPerCup),
      cell(item.gramsPerPiece),
    ].join(", "));
    lines.push(`# ${item.foodName}: source ${item.source}${item.note ? ` - ${item.note}` : ""}`);
  }
  for (const name of result.notFound) {
    lines.push(`# no trustworthy values found: ${name}`);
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

// UK labels give salt in grams, so accept "1.2g" as well as "1200mg"; a bare number is mg.
function parseCell(key: FieldKey, cell: string): number | null | undefined {
  if (!cell || cell === "-") {
    return undefined;
  }
  const match = cell.toLowerCase().replace(/\s+/g, "").match(/^(\d*\.?\d+)(mg|g)?$/);
  if (!match) {
    return null;
  }
  const amount = Number(match[1]);
  if (key === "saltMgPer100g") {
    return match[2] === "g" ? amount * 1000 : amount;
  }
  return match[2] ? null : amount;
}

function applyImport() {
  const problems: string[] = [];
  let applied = 0;

  for (const line of importText.value.split("\n")) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) {
      continue;
    }
    const [foodName, ...cells] = trimmed.split(",").map(part => part.trim());
    const row = rows.value.find(candidate =>
      [candidate.food.name, candidate.food.pluralName].some(label => normalise(label) === normalise(foodName)),
    );
    if (!row) {
      problems.push(`${foodName}: no such food`);
      continue;
    }

    const parsed = FIELDS.map((field, index) => ({ key: field.key, value: parseCell(field.key, cells[index] ?? "") }));
    const bad = parsed.find(entry => entry.value === null);
    if (bad) {
      problems.push(`${foodName}: check the ${bad.key} value`);
      continue;
    }
    if (parsed.every(entry => entry.value === undefined)) {
      problems.push(`${foodName}: no values`);
      continue;
    }
    for (const entry of parsed) {
      if (entry.value !== undefined) {
        row.draft[entry.key] = entry.value;
      }
    }
    applied += 1;
  }

  importDialog.value = false;
  importText.value = "";
  if (applied) {
    alert.success(i18n.t("data-pages.food-nutrition.import-applied", { count: applied }));
  }
  if (problems.length) {
    alert.error(i18n.t("data-pages.food-nutrition.import-problems", { problems: problems.join("; ") }));
  }
}

async function saveAll() {
  saving.value = true;
  let failed = 0;
  for (const row of dirtyRows.value) {
    const values = {} as Record<FieldKey, number | null>;
    for (const field of FIELDS) {
      values[field.key] = isBlank(row.draft[field.key]) ? null : Number(row.draft[field.key]);
    }
    // call the API directly so the store is refreshed once at the end, not once per row
    const { data } = await api.foods.updateOne(row.food.id, { ...row.food, ...values });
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
    alert.error(i18n.t("data-pages.food-nutrition.save-failed", { count: failed }));
  }
  else {
    alert.success(i18n.t("data-pages.food-nutrition.saved"));
  }
}
</script>
