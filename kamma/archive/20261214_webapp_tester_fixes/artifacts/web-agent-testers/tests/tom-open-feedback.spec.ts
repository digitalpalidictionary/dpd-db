// Compiled by web-agent-testers from an Explore-Compile-Replay trace.
// https://github.com/pierridotite/web-agent-testers
// Trace: tom-open-feedback
// Trace hash: sha256:2f972e04f3dd9b78ce683a993b9ba903331d1b01a6e72ce621c1d1b2c3f68ad0
// Do not edit by hand. Change the trace and compile again.
// Run: BASE_URL=https://your.site npx playwright test <this file>
import { test, expect, devices } from "@playwright/test";

test.use({
  ...devices["iPhone SE"],
  locale: "en-GB",
  baseURL: process.env.BASE_URL ?? "https://dpdict.net",
});

test("tom: Find out what the site offers and how to get in touch, in under two minutes.", async ({ page }) => {
  await test.step("s1: Open the site", async () => {
    await page.goto("/");
  });
  await test.step("s2: Back to metta entry to find its feedback link", async () => {
    await page.getByRole("textbox", { name: "search", exact: true }).fill("metta");
  });
  await test.step("s3: Enter to run the metta search", async () => {
    await page.keyboard.press("Enter");
  });
  await test.step("s4: Open metta 2 entry to reach its feedback button", async () => {
    await page.getByRole("link", { name: "metta 2", exact: true }).click();
  });
  await test.step("s5: Open feedback for metta 2 - look only, will not submit", async () => {
    await page.getByRole("link", { name: "feedback", exact: true }).nth(1).click();
  });
  await test.step("s6: Read rest of feedback panel - stop before any form submit", async () => {
    await page.evaluate(() => window.scrollBy(0, Math.round(window.innerHeight * 0.6)));
    await expect(page.getByRole("link", { name: "Add a missing word", exact: true })).toBeVisible(); // s6-visible-1
    await expect(page.getByRole("link", { name: "How to cite", exact: true })).toBeVisible(); // s6-visible-2
  });
});
