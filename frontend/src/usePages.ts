import { useState } from "react";
import { read } from "./private";

// Only the first page loads automatically. A deep link can point outside it.
export function usePages<T extends { id: string }>() {
  const [items, setItems] = useState<T[]>([]);
  const [next, setNext] = useState<number | null>(null);
  async function load(path: string, append = false) {
    const page = await read<{ items: T[]; next_cursor: number | null }>(
      path +
        (path.includes("?") ? "&" : "?") +
        "limit=25&cursor=" +
        (append ? next : 0),
    );
    setNext(page.next_cursor);
    setItems((previous) =>
      append
        ? [
            ...previous,
            ...page.items.filter(
              (item) => !previous.some((p) => p.id === item.id),
            ),
          ]
        : page.items,
    );
    return page.items;
  }
  function pin(item: T) {
    setItems((previous) =>
      previous.some((p) => p.id === item.id) ? previous : [item, ...previous],
    );
  }
  function clear() {
    setItems([]);
    setNext(null);
  }
  return { items, load, pin, clear, more: next !== null };
}
