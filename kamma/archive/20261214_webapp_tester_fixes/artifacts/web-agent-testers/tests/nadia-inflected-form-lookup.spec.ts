// Compiled by web-agent-testers from an Explore-Compile-Replay trace.
// https://github.com/pierridotite/web-agent-testers
// Trace: nadia-inflected-form-lookup
// Trace hash: sha256:0a4c2e4b9eeae1c4bcc315ccee9bf938cf09aab771a98b5d4927dfc4dd764387
// Do not edit by hand. Change the trace and compile again.
// Run: BASE_URL=https://your.site npx playwright test <this file>
import { test, expect, devices } from "@playwright/test";

test.use({
  ...devices["Desktop Chrome"],
  locale: "en-GB",
  baseURL: process.env.BASE_URL ?? "https://dpdict.net",
});

test("nadia: Understand what the site offers and its price, then do the main action end to end.", async ({ page }) => {
  await test.step("s1: Open the site", async () => {
    await page.goto("/");
  });
  await test.step("s2", async () => {
    await page.getByRole("textbox", { name: "search", exact: true }).fill("mettā");
  });
  await test.step("s3", async () => {
    await page.getByRole("button", { name: "search", exact: true }).click();
  });
  await test.step("s4", async () => {
    await page.getByRole("link", { name: "mettā", exact: true }).nth(0).click();
    await expect(page.getByRole("heading", { name: "grammar: mettā", exact: true })).toBeVisible(); // s4-visible-1
    await expect(page.getByText("fem. (+loc) goodwill (towards); friendliness (to); benevolence (for) [√mitt + *ā] ✔", { exact: true })).toBeVisible(); // s4-visible-2
  });
});
