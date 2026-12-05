// @ts-check
// NRX3 standards: ESLint flat config for TypeScript / JavaScript projects.
// Base: the typescript-eslint quickstart (https://typescript-eslint.io/getting-started/).
// The rules block maps kit rules (ts-js-dev.md) to ESLint rules where a core or typescript-eslint rule exists.
// Install: npm install --save-dev eslint @eslint/js typescript typescript-eslint
import js from '@eslint/js';
import { defineConfig } from 'eslint/config';
import tseslint from 'typescript-eslint';

export default defineConfig([
  {
    files: ['**/*.{js,cjs,mjs,jsx,ts,cts,mts,tsx}'],
    extends: [js.configs.recommended, tseslint.configs.recommended],
    rules: {
      'no-var': 'error', // TS-07
      'prefer-const': 'error', // TS-07
      curly: ['error', 'all'], // TS-21
      eqeqeq: ['error', 'always'], // TS-22
      'default-case': 'error', // TS-23
      'default-case-last': 'error', // TS-23
      'no-eval': 'error', // TS-34
      'no-implied-eval': 'error', // TS-34
      'no-with': 'error', // TS-34
      'no-debugger': 'error', // TS-34
      '@typescript-eslint/no-explicit-any': 'error', // TS-27: suppress with a justified eslint-disable comment
      '@typescript-eslint/ban-ts-comment': [
        'error',
        { 'ts-ignore': true, 'ts-expect-error': true, 'ts-nocheck': true },
      ], // TS-28
    },
  },
]);
