<template>
  <div v-if="summary && summary.countedIngredientCount > 0" class="d-flex flex-column align-center">
    <div class="d-flex align-center" style="font-size: larger;">
      <v-icon size="large" start color="primary">
        {{ $globals.icons.nutrition }}
      </v-icon>
      <span class="font-weight-bold opacity-80">{{ $t("recipe.nutrition") }}</span>
    </div>

    <div class="d-flex flex-wrap align-center justify-center ga-2 my-2">
      <v-btn-toggle
        v-model="mode"
        mandatory
        density="compact"
        variant="outlined"
        color="primary"
        divided
      >
        <v-btn value="serving" size="small" :disabled="!summary.perServing">
          {{ $t("recipe.nutrition-per-serving") }}
        </v-btn>
        <v-btn value="recipe" size="small">
          {{ $t("recipe.nutrition-whole-recipe") }}
        </v-btn>
      </v-btn-toggle>
      <div v-if="mode === 'serving'" class="d-flex align-center">
        <v-btn
          icon
          size="x-small"
          variant="text"
          :disabled="portions <= PORTION_STEP"
          :aria-label="'-'"
          @click="portions = Math.max(PORTION_STEP, portions - PORTION_STEP)"
        >
          <v-icon>{{ $globals.icons.minus }}</v-icon>
        </v-btn>
        <span class="text-body-2 mx-1 text-no-wrap">{{ $t("recipe.nutrition-portions", { count: portions }) }}</span>
        <v-btn
          icon
          size="x-small"
          variant="text"
          :aria-label="'+'"
          @click="portions += PORTION_STEP"
        >
          <v-icon>{{ $globals.icons.createAlt }}</v-icon>
        </v-btn>
      </div>
    </div>

    <v-table v-if="values" density="compact" class="nutrition-table bg-transparent">
      <tbody>
        <tr v-for="row in rows" :key="row.label" :class="{ 'text-medium-emphasis': row.secondary }">
          <td :class="{ 'pl-6': row.secondary }">
            {{ row.label }}
          </td>
          <td class="text-right font-weight-medium">
            {{ row.text }}
          </td>
        </tr>
      </tbody>
    </v-table>

    <v-btn
      v-if="values"
      color="primary"
      variant="tonal"
      class="mt-2"
      :prepend-icon="copied ? $globals.icons.clipboardCheck : $globals.icons.contentCopy"
      @click="copy(loseitText)"
    >
      {{ copied ? $t("recipe.nutrition-copied") : $t("recipe.nutrition-copy-for-loseit") }}
    </v-btn>

    <div v-if="summary.missingIngredientCount > 0" class="text-caption opacity-60 text-center mt-2">
      <span>{{ $t("recipe.nutrition-missing-ingredients", { count: summary.missingIngredientCount }) }}</span>
      <span class="d-block">{{ missingNames }}</span>
      <NuxtLink to="/group/data/food-nutrition">
        {{ $t("recipe.nutrition-fix-missing") }}
      </NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useClipboard } from "@vueuse/core";
import { useUserApi } from "~/composables/api";
import type { NutritionValues, RecipeNutritionSummary } from "~/lib/api/types/recipe";

interface Props {
  recipeSlug: string;
  recipeName?: string;
  scale?: number;
}
const props = withDefaults(defineProps<Props>(), {
  recipeName: "",
  scale: 1,
});

const PORTION_STEP = 0.5;

const api = useUserApi();
const { copy, copied } = useClipboard({ legacy: true });
const i18n = useI18n();
const summary = ref<RecipeNutritionSummary | null>(null);
const mode = ref<"serving" | "recipe">("serving");
const portions = ref(1);

async function fetchNutrition() {
  const { data } = await api.recipes.getNutrition(props.recipeSlug);
  summary.value = data;
  if (!data?.perServing) {
    mode.value = "recipe";
  }
}

watch(() => props.recipeSlug, fetchNutrition, { immediate: true });

// per-serving values need the recipe to have servings; fall back to the whole recipe otherwise
const values = computed<NutritionValues | null>(() => {
  if (!summary.value) {
    return null;
  }
  if (mode.value === "recipe") {
    return multiply(summary.value.total, props.scale);
  }
  return summary.value.perServing ? multiply(summary.value.perServing, portions.value) : null;
});

function multiply(source: NutritionValues, factor: number): NutritionValues {
  return Object.fromEntries(
    Object.entries(source).map(([key, amount]) => [key, (amount as number) * factor]),
  ) as unknown as NutritionValues;
}

function round(amount: number, places = 1): string {
  return (Math.round(amount * 10 ** places) / 10 ** places).toString();
}

// Loseit's custom food form asks for these in this order (we have no cholesterol or saturated fat)
const rows = computed(() => {
  const v = values.value;
  if (!v) {
    return [];
  }
  return [
    { label: i18n.t("recipe.nutrition-calories"), text: `${round(v.calories, 0)} kcal` },
    { label: i18n.t("recipe.nutrition-fat"), text: `${round(v.fatG)} g` },
    { label: i18n.t("recipe.nutrition-sodium"), text: `${round(v.sodiumMg, 0)} mg` },
    { label: i18n.t("recipe.nutrition-salt"), text: `${round(v.saltMg, 0)} mg`, secondary: true },
    { label: i18n.t("recipe.nutrition-carbs"), text: `${round(v.carbsG)} g` },
    { label: i18n.t("recipe.nutrition-fiber"), text: `${round(v.fiberG)} g`, secondary: true },
    { label: i18n.t("recipe.nutrition-sugar"), text: `${round(v.sugarG)} g`, secondary: true },
    { label: i18n.t("recipe.nutrition-protein"), text: `${round(v.proteinG)} g` },
  ];
});

const missingNames = computed(() => (summary.value?.missingIngredients ?? []).map(item => item.name).join(", "));

// One line per value in the order Loseit asks for them, so each can be typed in as it is read.
const loseitText = computed(() => {
  const v = values.value;
  if (!v) {
    return "";
  }
  const heading = mode.value === "serving"
    ? `${props.recipeName} (${i18n.t("recipe.nutrition-portions", { count: portions.value })})`
    : `${props.recipeName} (${i18n.t("recipe.nutrition-whole-recipe")})`;
  return [
    heading.trim(),
    `Calories: ${round(v.calories, 0)} kcal`,
    `Fat: ${round(v.fatG)} g`,
    `Sodium: ${round(v.sodiumMg, 0)} mg`,
    `Carbs: ${round(v.carbsG)} g`,
    `Fibre: ${round(v.fiberG)} g`,
    `Sugar: ${round(v.sugarG)} g`,
    `Protein: ${round(v.proteinG)} g`,
  ].join("\n");
});
</script>

<style scoped>
.nutrition-table {
  min-width: 220px;
}
</style>
