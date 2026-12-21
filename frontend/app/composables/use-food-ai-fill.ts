import { alert } from "~/composables/use-toast";
import { useGroupSelf } from "~/composables/use-groups";

interface FillResult<S> {
  suggestions?: S[];
  notFound?: string[];
}

// Max foods asked about per click, and per request. Each request makes Claude search the web, so
// batches stay small and the total is capped to keep cost predictable.
const MAX_FOODS = 24;
const BATCH_SIZE = 6;

export function useFoodAIFill() {
  const { group } = useGroupSelf();
  const aiEnabled = computed(() => !!group.value?.aiProviderSettings?.aiEnabled);
  const running = ref(false);
  const progress = reactive({ done: 0, total: 0 });

  async function fill<S>(
    foodIds: string[],
    call: (ids: string[]) => Promise<{ data: FillResult<S> | null }>,
  ): Promise<{ suggestions: S[]; notFound: string[]; skipped: number }> {
    const ids = foodIds.slice(0, MAX_FOODS);
    const suggestions: S[] = [];
    const notFound: string[] = [];

    running.value = true;
    progress.done = 0;
    progress.total = ids.length;
    try {
      for (let i = 0; i < ids.length; i += BATCH_SIZE) {
        const batch = ids.slice(i, i + BATCH_SIZE);
        const { data } = await call(batch);
        if (!data) {
          alert.error("Claude request failed. Check the AI provider settings, then try again.");
          break;
        }
        suggestions.push(...(data.suggestions ?? []));
        notFound.push(...(data.notFound ?? []));
        progress.done += batch.length;
      }
    }
    finally {
      running.value = false;
    }
    return { suggestions, notFound, skipped: foodIds.length - ids.length };
  }

  return { aiEnabled, running, progress, fill };
}
