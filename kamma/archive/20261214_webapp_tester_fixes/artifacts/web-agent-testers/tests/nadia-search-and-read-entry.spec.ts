// Compiled by web-agent-testers from an Explore-Compile-Replay trace.
// https://github.com/pierridotite/web-agent-testers
// Trace: nadia-search-and-read-entry
// Trace hash: sha256:f3a394ecd90bbd8d75ff4f65b0ad188cc9521a0b5350729468e31b6ebe61e034
// Do not edit by hand. Change the trace and compile again.
// Run: BASE_URL=https://your.site npx playwright test <this file>
import { test, expect, devices, type Locator } from "@playwright/test";

test.use({
  ...devices["Desktop Chrome"],
  locale: "en-GB",
  baseURL: process.env.BASE_URL ?? "https://dpdict.net",
});

/** A bug written as a test: reported while it is there, without stopping the path; reported again once fixed. */
async function knownBug(id: string, check: () => Promise<void>): Promise<void> {
  try {
    await check();
  } catch {
    test.info().annotations.push({ type: "known bug", description: `${id} is still there` });
    return;
  }
  test.info().annotations.push({ type: "bug fixed", description: `${id} now holds: record it as held in the trace` });
}

/** Scrolls as a mouse wheel or a swipe over the element does: the nearest box around it (itself first) that can still scroll that way, else the page. */
async function scrollArea(target: Locator, direction: "up" | "down" | "left" | "right"): Promise<void> {
  await target.evaluate((el, direction) => {
    const down = direction === "down" || direction === "right";
    const y = direction === "up" || direction === "down";
    const doc = el.ownerDocument;
    for (let box: Element | null = el; box && box !== doc.scrollingElement && box !== doc.body; box = box.parentElement) {
      const s = getComputedStyle(box);
      const room = y ? box.scrollHeight - box.clientHeight : box.scrollWidth - box.clientWidth;
      const at = y ? box.scrollTop : box.scrollLeft;
      if (!/auto|scroll|overlay/.test(y ? s.overflowY : s.overflowX) || room < 1 || (down ? at >= room - 1 : at <= 0)) continue;
      const step = Math.round((y ? box.clientHeight : box.clientWidth) * 0.6) * (down ? 1 : -1);
      box.scrollBy({ left: y ? 0 : step, top: y ? step : 0, behavior: "instant" });
      return;
    }
    const view = doc.defaultView as Window;
    const step = Math.round((y ? view.innerHeight : view.innerWidth) * 0.6) * (down ? 1 : -1);
    view.scrollBy({ left: y ? 0 : step, top: y ? step : 0, behavior: "instant" });
  }, direction);
}

/** The problems an accessibility measure finds on an element now: none when its check holds. */
async function problems(element: Locator, measure: (el: Element) => Measure): Promise<string[]> {
  // Said as a problem rather than waited for, so that expect.poll measures again until the element is there
  if ((await element.count()) === 0) return ["the element is not on the page"];
  return (await element.evaluate(measure)).problems;
}

test("nadia: Understand what the site offers and its price, then do the main action end to end.", async ({ page }) => {
  await test.step("s1: Open the site", async () => {
    await page.goto("/");
  });
  await test.step("s2", async () => {
    await page.getByRole("textbox", { name: "search", exact: true }).fill("metta");
  });
  await test.step("s3", async () => {
    await page.getByRole("button", { name: "search", exact: true }).click();
  });
  await test.step("s4", async () => {
    await page.getByRole("link", { name: "metta 1", exact: true }).click();
  });
  await test.step("s5", async () => {
    await page.getByRole("link", { name: "grammar", exact: true }).nth(0).click();
  });
  await test.step("s6", async () => {
    await page.getByRole("link", { name: "examples", exact: true }).nth(0).click();
  });
  await test.step("s7", async () => {
    await page.getByRole("link", { name: "declension", exact: true }).nth(0).click();
  });
  await test.step("s8", async () => {
    await scrollArea(page.getByRole("heading", { name: "metta 1", exact: true }), "down");
    await expect(page.getByText("abyāpajja, avera, mettāvihārī, sametta", { exact: true })).toBeVisible(); // s8-visible-1
    await expect(page.getByText("metta ¹ is a adj declension (like samannāgata)", { exact: true })).toBeVisible(); // s8-visible-2
    await expect(page.getByText("metta ¹ is a adj declension (like samannāgata)", { exact: true })).toBeVisible(); // s8-visible-3
    await expect(page.getByText("metto", { exact: true })).toBeVisible(); // s8-visible-4
    await expect(page.getByText("abyāpajja, avera, mettāvihārī, sametta", { exact: true })).toBeVisible(); // s8-visible-5
    // Known bug s8-targetSize-6: this check was false when the path was recorded.
    await knownBug("s8-targetSize-6", async () => {
      await expect.poll(() => problems(page.getByRole("tab", { name: "DPD", exact: true }), targetSize), { timeout: 2000 }).toEqual([]);
    });
    await expect(page.getByText("MN31 cūḷagosiṅgasuttaṃ", { exact: true })).toBeVisible(); // s8-visible-7
    // Known bug s8-targetSize-8: this check was false when the path was recorded.
    await knownBug("s8-targetSize-8", async () => {
      await expect.poll(() => problems(page.getByRole("button", { name: "?", exact: true }), targetSize), { timeout: 2000 }).toEqual([]);
    });
  });
});

// The measures of the accessibility checks above, run in the page. They are copied from
// web-agent-testers (scripts/a11y.ts), so that this test needs nothing but Playwright.

/** What a measure found: the values in words, and the problems (none when the check holds). */
interface Measure {
  /** What was measured, in words: sizes, colours, ratios. */
  measured: string;
  /** Why the check does not hold, one sentence each; empty when it holds. */
  problems: string[];
  /** Where the measured elements are, in CSS px in their document's viewport, to ring them on a screenshot. */
  boxes: { x: number; y: number; w: number; h: number }[];
  /** Why the measure cannot decide, such as a text on a photo: then a check is neither true nor false. */
  unmeasured?: string;
}

/**
 * The size of a target (WCAG 2.5.8): at least 24 by 24 CSS px, as drawn. A link inside a
 * sentence is left out, as the rule does. The rule's spacing exception (a smaller target with
 * nothing else within 24 px) is not applied: a small target is hard to hit wherever it is.
 */
function targetSize(el: Element): Measure {
  const r = el.getBoundingClientRect();
  const px = (n: number): string => String(Math.round(n * 10) / 10);
  const size = `${px(r.width)} x ${px(r.height)} px`;
  const boxes = [{ x: r.left, y: r.top, w: r.width, h: r.height }];
  const text = (e: Element): string => ((e as HTMLElement).innerText ?? e.textContent ?? "").replace(/\s+/g, " ").trim();
  const block = el.closest("p,li,dd,td,blockquote,figcaption");
  const inline = (el.ownerDocument.defaultView as Window).getComputedStyle(el).display === "inline";
  if (el.tagName === "A" && inline && block && text(block).length > text(el).length + 10) {
    return { measured: `${size}, a link inside a sentence: the 24 px rule leaves it out`, problems: [], boxes };
  }
  const short = [r.width < 24 ? "wide" : "", r.height < 24 ? "high" : ""].filter(Boolean).join(" and ");
  return { measured: `${size} (a target needs 24 x 24 px)`, problems: short ? [`the target is ${size}: under 24 px ${short}`] : [], boxes };
}
