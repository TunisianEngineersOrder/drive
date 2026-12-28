/**
 * Name, look and language of OIT, only in the images OIT builds. Without the
 * switch the application is upstream's, which is what their tests check.
 */
export const IS_OIT = process.env.NEXT_PUBLIC_OIT_BRAND === "true";

export const OIT_FAVICON = "/assets/oit/favicon.png";

if (IS_OIT && typeof document !== "undefined") {
  // theme.css hangs on this attribute
  document.documentElement.dataset.brand = "oit";
}
