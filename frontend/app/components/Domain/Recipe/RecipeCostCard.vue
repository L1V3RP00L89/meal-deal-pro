<template>
  <div v-if="cost && cost.pricedIngredientCount > 0" class="d-flex flex-column align-center">
    <v-row
      no-gutters
      class="d-flex flex-no-wrap align-center justify-center"
      style="font-size: larger;"
    >
      <v-icon
        size="large"
        start
        color="primary"
      >
        {{ $globals.icons.currencyGbp }}
      </v-icon>
      <p class="my-0 text-no-wrap">
        <span class="font-weight-bold opacity-80">{{ $t("recipe.estimated-cost") }}</span><br>
        £{{ formatPence(cost.totalCostPence * scale) }}
        <template v-if="cost.costPerServingPence != null">
          <span class="opacity-60">({{ $t("recipe.cost-per-serving") }}: £{{ formatPence(cost.costPerServingPence) }})</span>
        </template>
      </p>
    </v-row>
    <p v-if="cost.unpricedIngredientCount > 0" class="text-caption opacity-60 my-0">
      {{ $t("recipe.cost-unpriced-ingredients", { count: cost.unpricedIngredientCount }) }}
    </p>
  </div>
</template>

<script setup lang="ts">
import { useUserApi } from "~/composables/api";
import type { RecipeCostSummary } from "~/lib/api/types/recipe";

interface Props {
  recipeSlug: string;
  scale?: number;
}
const props = withDefaults(defineProps<Props>(), {
  scale: 1,
});

const api = useUserApi();
const cost = ref<RecipeCostSummary | null>(null);

function formatPence(pence: number): string {
  return (pence / 100).toFixed(2);
}

async function fetchCost() {
  const { data } = await api.recipes.getCost(props.recipeSlug);
  cost.value = data;
}

watch(() => props.recipeSlug, fetchCost, { immediate: true });
</script>
