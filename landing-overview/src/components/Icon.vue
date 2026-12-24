<script setup>
// Same warehouse-label icon family as landing/src/icons.py: dark 2.25 stroke with one red accent.
defineProps({ name: { type: String, required: true } })
const ICONS = {
  lot: ['M10 22 32 12l22 10v24L32 56 10 46zM10 22l22 10 22-10M32 32v24', 'M16 35l10 4.5M16 41l10 4.5'],
  stock: ['M8 50h20V38H8zM8 38h20V26H8zM36 50h20V38H36zM14 44h8M42 44h8M14 32h8M4 54h56', 'M38 22h16M38 28h16M50 16 42 34'],
  buy: ['M14 10h28v44H14zM20 20h16M20 27h16M20 34h9M51 40a9 9 0 1 1-18 0 9 9 0 0 1 18 0M48.5 46.5 56 54', 'M38 40l3 3 5-6'],
  plan: ['M8 8v48h50M14 20l9 6 8-3 9 12 8 4 6 9', 'M8 38h50'],
}
</script>
<template>
  <svg class="ico" viewBox="0 0 64 64" fill="none" stroke-width="2.25" aria-hidden="true">
    <path :d="ICONS[name][0]" stroke="#111" /><path :d="ICONS[name][1]" stroke="#C8373A" />
  </svg>
</template>
