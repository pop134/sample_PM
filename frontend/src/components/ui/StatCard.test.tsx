import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { StatCard } from "@/components/ui/StatCard";

describe("StatCard", () => {
  it("renders label, value and hint", () => {
    render(<StatCard label="Temperature" value="15.0°C" hint="Feels like 14°C" />);
    expect(screen.getByText("Temperature")).toBeInTheDocument();
    expect(screen.getByText("15.0°C")).toBeInTheDocument();
    expect(screen.getByText("Feels like 14°C")).toBeInTheDocument();
  });
});
