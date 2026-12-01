"use client";

import { useEffect, useState } from "react";

import { getHealth, type HealthPayload } from "@/lib/api";

type State = {
  loading: boolean;
  health: HealthPayload | null;
  error: string | null;
};

export function useHealth(): State {
  const [state, setState] = useState<State>({
    loading: true,
    health: null,
    error: null,
  });

  useEffect(() => {
    let cancelled = false;

    getHealth()
      .then((health) => {
        if (!cancelled) setState({ loading: false, health, error: null });
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setState({
            loading: false,
            health: null,
            error: err instanceof Error ? err.message : "Unknown error",
          });
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  return state;
}
