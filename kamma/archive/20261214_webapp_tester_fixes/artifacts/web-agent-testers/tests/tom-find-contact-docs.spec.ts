// Compiled by web-agent-testers from an Explore-Compile-Replay trace.
// https://github.com/pierridotite/web-agent-testers
// Trace: tom-find-contact-docs
// Trace hash: sha256:8342e8cd9eaabae46f0b0bad7c67592c3dc6aa9c982b11337f5453b8d9782f37
// Do not edit by hand. Change the trace and compile again.
// Run: BASE_URL=https://your.site npx playwright test <this file>
import { test, expect, devices, type BrowserContext, type Locator, type Page } from "@playwright/test";

test.use({
  ...devices["iPhone SE"],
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

/** Tab n, counted from 1 in the order the tabs opened, once it is open. The steps after this one act in it. */
async function tab(context: BrowserContext, n: number): Promise<Page> {
  await expect.poll(() => context.pages().length, { message: `tab ${n} should be open` }).toBeGreaterThanOrEqual(n);
  const page = context.pages()[n - 1] as Page;
  await page.bringToFront();
  await page.waitForLoadState("domcontentloaded");
  return page;
}

/** The problems an accessibility measure finds on an element now: none when its check holds. */
async function problems(element: Locator, measure: (el: Element) => Measure): Promise<string[]> {
  // Said as a problem rather than waited for, so that expect.poll measures again until the element is there
  if ((await element.count()) === 0) return ["the element is not on the page"];
  return (await element.evaluate(measure)).problems;
}

test("tom: Find out what the site offers and how to get in touch, in under two minutes.", async ({ page, context }) => {
  await test.step("s1: Open the site", async () => {
    await page.goto("/");
  });
  await test.step("s2: Envelope icon looks like the contact/feedback route - Tom checking it first", async () => {
    await page.getByRole("link", { name: "📧", exact: true }).click();
  });
  await test.step("s3: Second tap on envelope to actually open Email updates", async () => {
    await page.getByRole("link", { name: "📧 Email updates", exact: true }).click();
  });
  await test.step("s4: Peek at what envelope opened - is this how to get in touch?", async () => {
    page = await tab(context, 2);
  });
  await test.step("s5: Not contact - close Google form tab, back to DPD", async () => {
    await page.close();
    page = await tab(context, 1);
  });
  await test.step("s6: Tom wants to know what DPD is and how to get in touch - trying more information", async () => {
    await page.getByRole("link", { name: "more information", exact: true }).click();
  });
  await test.step("s7: See what more information opened in docs", async () => {
    page = await tab(context, 3);
  });
  await test.step("s8: Look further down docs for contact or feedback", async () => {
    await page.evaluate(() => window.scrollBy(0, Math.round(window.innerHeight * 0.6)));
  });
  await test.step("s9: Back to dictionary - docs used extra tabs and time", async () => {
    page = await tab(context, 1);
  });
  await test.step("s10: Try the ? help button - maybe it explains contact/feedback", async () => {
    await page.getByRole("button", { name: "?", exact: true }).click();
    await expect(page.getByRole("link", { name: "Click here", exact: true })).toBeVisible(); // s10-visible-1
    // Known bug s10-targetSize-2: this check was false when the path was recorded.
    await knownBug("s10-targetSize-2", async () => {
      await expect.poll(() => problems(page.getByRole("button", { name: "? Velthuis typing: aa > ā ii > ī uu > ū \"n > ṅ ~n > ñ .t > ṭ .d > ḍ .n > ṇ .m > ṃ .l > ḷ", exact: true }), targetSize), { timeout: 2000 }).toEqual([]);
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
