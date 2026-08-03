import { describe, expect, it } from "vitest";

import { fmt, temperature, windDirection } from "@/lib/format";

describe("format helpers", () => {
  it("formats numbers and handles null", () => {
    expect(fmt(3.14159, 2)).toBe("3.14");
    expect(fmt(null)).toBe("—");
  });

  it("formats temperature", () => {
    expect(temperature(20)).toBe("20.0°C");
    expect(temperature(null)).toBe("—");
  });

  it("maps wind bearing to a compass direction", () => {
    expect(windDirection(0)).toBe("N");
    expect(windDirection(90)).toBe("E");
    expect(windDirection(180)).toBe("S");
    expect(windDirection(270)).toBe("W");
    expect(windDirection(null)).toBe("—");
  });
});
