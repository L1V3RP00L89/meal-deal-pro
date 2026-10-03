// @ts-check
import stylistic from "@stylistic/eslint-plugin";
import withNuxt from "./.nuxt/eslint.config.mjs";

export default withNuxt({
  plugins: {
    "@stylistic": stylistic,
  },
  rules: {
    "@stylistic/max-statements-per-line": "off",
    "@stylistic/no-tabs": ["error"],
    "@stylistic/no-mixed-spaces-and-tabs": ["error", "smart-tabs"],
    "@typescript-eslint/no-explicit-any": "off",
    "import/no-extraneous-dependencies": ["error"],
    "vue/first-attribute-linebreak": "error",
    "vue/html-closing-bracket-newline": "error",
    "vue/max-attributes-per-line": [
      "error",
      {
        singleline: 5,
        multiline: 1,
      },
    ],
    "vue/no-mutating-props": "error",
    "vue/no-v-html": "error",
    "vue/component-api-style": ["error", ["script-setup"]],
  },
}, {
  // Auto-generated from Pydantic schemas (task dev:generate) - never hand-edited. A field-less
  // schema (e.g. a marker/base class) renders as `interface Foo {}`, which this rule flags, but
  // there's no hand-written code here to fix - only the backend schema would need a field.
  files: ["app/lib/api/types/**/*.ts"],
  rules: {
    "@typescript-eslint/no-empty-object-type": "off",
  },
});
