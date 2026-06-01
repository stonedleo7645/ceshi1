# UI To Vue — Skill Instructions

Convert UI screenshots or design exports to Vue 3 Composition API components in batch.

## Overview

Supports **Vant**, **Element Plus**, and **Ant Design Vue**. Groups related screenshots by page into list/detail/form/loading/empty states, auto-maps to native UI library components.

| Field        | Value                               |
| ------------ | ----------------------------------- |
| Identifier   | `affaan-m-ecc-ui-to-vue`            |
| Version      | 1.0.2                               |
| Author       | affaan-m                            |
| Category     | web-frontend-development             |

## Usage

```bash
npx ui-to-vue --input <screenshots-dir> --ui <vant|element-plus|ant-design-vue> --output <output-dir>
```

### Options

| Option     | Description                                  |
| ---------- | -------------------------------------------- |
| `--input`  | Directory containing UI screenshots/images    |
| `--ui`     | Target UI library: vant, element-plus, ant-design-vue |
| `--output` | Output directory for generated components     |
| `--config` | Path to custom config file                    |

## Features

- Page-priority asset placement
- Module-shared asset prioritization
- Shared component extraction (UI areas appearing 2+ times)
- Router wiring and page component generation
- Loading state, empty state, error state handling per page

## Output Structure

```
output/
├── pages/           # Page-level components
├── components/      # Shared extracted components
├── router/          # Router configuration
├── assets/          # Optimized assets
└── types/           # TypeScript type definitions
```
