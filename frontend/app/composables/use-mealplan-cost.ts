import { format } from "date-fns";
import type { DateRange } from "./use-group-mealplan";
import { useAsyncKey } from "./use-utils";
import { useUserApi } from "~/composables/api";

export const useMealplanCost = function (range: Ref<DateRange>) {
  const api = useUserApi();

  const { data: costSummary, refresh } = useAsyncData(useAsyncKey(), async () => {
    const { data } = await api.mealplans.getCost(
      format(range.value.start, "yyyy-MM-dd"),
      format(range.value.end, "yyyy-MM-dd"),
    );
    return data;
  });

  watch(range, refresh);

  const dailyCostByDate = computed<Record<string, number>>(() => {
    const byDate: Record<string, number> = {};
    for (const day of costSummary.value?.dailyCosts ?? []) {
      byDate[day.date] = day.totalCostPence ?? 0;
    }
    return byDate;
  });

  return { costSummary, dailyCostByDate, refresh };
};
