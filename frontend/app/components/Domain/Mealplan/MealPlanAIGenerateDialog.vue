<template>
  <v-dialog v-model="dialog" max-width="760" scrollable>
    <v-card>
      <v-card-title class="d-flex align-center">
        <v-icon start>
          {{ $globals.icons.robot }}
        </v-icon>
        {{ $t("meal-plan.ai-title") }}
      </v-card-title>

      <v-card-text style="max-height: 70vh">
        <template v-if="!plan">
          <p class="text-medium-emphasis mb-1">
            {{ $t("meal-plan.ai-help") }}
          </p>
          <p class="mb-4 font-weight-medium">
            {{ $t("meal-plan.ai-range", { start: startDate, end: endDate }) }}
          </p>
          <v-alert v-if="tooLong" type="warning" variant="tonal" density="compact" class="mb-4">
            {{ $t("meal-plan.ai-range-too-long") }}
          </v-alert>

          <v-select
            v-model="form.entryTypes"
            :items="planTypeOptions"
            item-title="text"
            item-value="value"
            :label="$t('meal-plan.ai-meals')"
            multiple
            chips
            density="compact"
            variant="outlined"
          />
          <v-row dense>
            <v-col cols="12" sm="6">
              <v-number-input
                v-model="form.dailyCaloriesTarget"
                :label="$t('meal-plan.ai-calories')"
                :min="0"
                :step="50"
                control-variant="hidden"
                density="compact"
                variant="outlined"
                clearable
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-number-input
                v-model="form.caloriesTolerancePct"
                :label="$t('meal-plan.ai-tolerance')"
                :min="0"
                :max="100"
                control-variant="hidden"
                density="compact"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-number-input
                v-model="form.dailyProteinMinG"
                :label="$t('meal-plan.ai-protein')"
                :min="0"
                control-variant="hidden"
                density="compact"
                variant="outlined"
                clearable
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-number-input
                v-model="form.budgetPounds"
                :label="$t('meal-plan.ai-budget')"
                :min="0"
                control-variant="hidden"
                density="compact"
                variant="outlined"
                clearable
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-number-input
                v-model="form.maxRepeats"
                :label="$t('meal-plan.ai-max-repeats')"
                :min="1"
                :max="14"
                control-variant="hidden"
                density="compact"
                variant="outlined"
              />
            </v-col>
          </v-row>
          <v-text-field
            v-model="form.exclusions"
            :label="$t('meal-plan.ai-exclusions')"
            density="compact"
            variant="outlined"
            class="mb-2"
          />
          <v-text-field
            v-model="form.preferences"
            :label="$t('meal-plan.ai-preferences')"
            density="compact"
            variant="outlined"
          />
        </template>

        <template v-else>
          <p v-if="plan.rationale" class="mb-3">
            {{ plan.rationale }}
          </p>
          <v-alert v-if="plan.violations?.length" type="warning" variant="tonal" density="compact" class="mb-3">
            <div class="font-weight-medium">
              {{ $t("meal-plan.ai-missed") }}
            </div>
            <ul class="ml-4">
              <li v-for="violation in plan.violations" :key="violation">
                {{ violation }}
              </li>
            </ul>
          </v-alert>
          <v-alert v-if="plan.warnings?.length" type="info" variant="tonal" density="compact" class="mb-3">
            <ul class="ml-4">
              <li v-for="warning in plan.warnings" :key="warning">
                {{ warning }}
              </li>
            </ul>
          </v-alert>
          <p v-if="plan.skippedSlots" class="text-medium-emphasis mb-3">
            {{ $t("meal-plan.ai-skipped", { count: plan.skippedSlots }) }}
          </p>

          <div v-for="day in days" :key="day.date" class="mb-3">
            <div class="d-flex flex-wrap align-baseline">
              <span class="text-subtitle-1 font-weight-medium">{{ dayLabel(day.date) }}</span>
              <v-spacer />
              <span class="text-caption text-medium-emphasis">
                {{ $t("meal-plan.ai-day-totals", day.totals) }}
              </span>
            </div>
            <v-list density="compact" class="py-0">
              <v-list-item v-for="entry in day.entries" :key="entry.key" class="px-0">
                <v-list-item-title>
                  <span class="text-medium-emphasis text-capitalize">{{ entry.entryType }}</span>
                  · {{ entry.recipeName }}
                </v-list-item-title>
                <v-list-item-subtitle>
                  {{ entry.calories != null ? `${Math.round(entry.calories)} kcal` : "no nutrition data" }}
                  <template v-if="entry.proteinG != null">
                    · {{ Math.round(entry.proteinG) }} g protein
                  </template>
                  · {{ entry.costPence != null ? `£${(entry.costPence / 100).toFixed(2)}` : "no price data" }}
                  <template v-if="entry.note">
                    · {{ entry.note }}
                  </template>
                </v-list-item-subtitle>
                <template #append>
                  <v-btn :icon="$globals.icons.close" size="small" variant="text" @click="removeEntry(entry.key)" />
                </template>
              </v-list-item>
            </v-list>
          </div>
          <v-divider class="my-2" />
          <div class="text-subtitle-1">
            {{ $t("meal-plan.ai-total") }}: £{{ (totalCostPence / 100).toFixed(2) }}
          </div>
        </template>
      </v-card-text>

      <v-card-actions>
        <v-btn variant="text" @click="dialog = false">
          {{ $t("general.cancel") }}
        </v-btn>
        <v-spacer />
        <template v-if="!plan">
          <v-btn color="primary" variant="flat" :loading="generating" :disabled="!canGenerate" @click="generate">
            {{ $t("meal-plan.ai-generate-button") }}
          </v-btn>
        </template>
        <template v-else>
          <v-btn variant="outlined" :disabled="applying" @click="plan = null">
            {{ $t("meal-plan.ai-regenerate") }}
          </v-btn>
          <v-btn color="success" variant="flat" :loading="applying" :disabled="!keptEntries.length" @click="apply">
            {{ $t("meal-plan.ai-apply", { count: keptEntries.length }) }}
          </v-btn>
        </template>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup lang="ts">
import { differenceInCalendarDays, format, parseISO } from "date-fns";
import { useUserApi } from "~/composables/api";
import { usePlanTypeOptions } from "~/composables/use-group-mealplan";
import { alert } from "~/composables/use-toast";
import type { GeneratedMealEntry, GeneratedMealPlan, PlanEntryType } from "~/lib/api/types/meal-plan";

const props = defineProps<{
  startDate: string;
  endDate: string;
}>();

const emit = defineEmits<{
  (e: "applied"): void;
}>();

const dialog = defineModel<boolean>({ default: false });

const i18n = useI18n();
const api = useUserApi();
const planTypeOptions = usePlanTypeOptions();

const form = reactive({
  entryTypes: ["dinner"] as PlanEntryType[],
  dailyCaloriesTarget: null as number | null,
  caloriesTolerancePct: 10,
  dailyProteinMinG: null as number | null,
  budgetPounds: null as number | null,
  maxRepeats: 1,
  exclusions: "",
  preferences: "",
});

const plan = ref<GeneratedMealPlan | null>(null);
const removed = ref<Set<string>>(new Set());
const generating = ref(false);
const applying = ref(false);

const tooLong = computed(() => differenceInCalendarDays(parseISO(props.endDate), parseISO(props.startDate)) >= 14);
const canGenerate = computed(() => !tooLong.value && form.entryTypes.length > 0);

type KeyedEntry = GeneratedMealEntry & { key: string };

const keptEntries = computed<KeyedEntry[]>(() =>
  (plan.value?.entries ?? [])
    .map(entry => ({ ...entry, key: `${entry.date}|${entry.entryType}` }))
    .filter(entry => !removed.value.has(entry.key)),
);

const days = computed(() => {
  const grouped = new Map<string, KeyedEntry[]>();
  for (const entry of keptEntries.value) {
    grouped.set(entry.date, [...(grouped.get(entry.date) ?? []), entry]);
  }
  return [...grouped.entries()].map(([date, entries]) => ({
    date,
    entries,
    totals: {
      calories: Math.round(entries.reduce((sum, e) => sum + (e.calories ?? 0), 0)),
      protein: Math.round(entries.reduce((sum, e) => sum + (e.proteinG ?? 0), 0)),
      cost: (entries.reduce((sum, e) => sum + (e.costPence ?? 0), 0) / 100).toFixed(2),
    },
  }));
});

const totalCostPence = computed(() => keptEntries.value.reduce((sum, e) => sum + (e.costPence ?? 0), 0));

function dayLabel(date: string): string {
  return format(parseISO(date), "EEEE d MMM");
}

function removeEntry(key: string) {
  removed.value = new Set([...removed.value, key]);
}

watch(dialog, (open) => {
  if (open) {
    plan.value = null;
    removed.value = new Set();
  }
});

async function generate() {
  generating.value = true;
  try {
    const { data } = await api.mealplans.generate({
      startDate: props.startDate,
      endDate: props.endDate,
      entryTypes: form.entryTypes as [PlanEntryType, ...PlanEntryType[]],
      dailyCaloriesTarget: form.dailyCaloriesTarget || null,
      caloriesTolerancePct: form.caloriesTolerancePct ?? 10,
      dailyProteinMinG: form.dailyProteinMinG || null,
      budgetPounds: form.budgetPounds || null,
      maxRepeats: form.maxRepeats || 1,
      exclusions: form.exclusions,
      preferences: form.preferences,
    } as never);
    if (!data) {
      alert.error(i18n.t("meal-plan.ai-failed"));
      return;
    }
    removed.value = new Set();
    plan.value = data;
  }
  finally {
    generating.value = false;
  }
}

async function apply() {
  applying.value = true;
  let created = 0;
  try {
    for (const entry of keptEntries.value) {
      const { data } = await api.mealplans.createOne({
        date: entry.date,
        entryType: entry.entryType,
        title: "",
        text: entry.note ?? "",
        recipeId: entry.recipeId,
      });
      if (data) created += 1;
    }
  }
  finally {
    applying.value = false;
  }
  if (created) {
    alert.success(i18n.t("meal-plan.ai-applied", { count: created }));
    emit("applied");
  }
  dialog.value = false;
}
</script>
