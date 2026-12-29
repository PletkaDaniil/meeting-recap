<template>
  <svg class="illustration" :class="{ animated }" viewBox="0 0 220 200" aria-hidden="true">
    <!-- задний лист -->
    <g transform="rotate(-7 90 105)">
      <rect class="sheet back" x="34" y="24" width="124" height="160" rx="6" />
      <path class="ink faint" d="M50 46h88M50 58h76M50 70h92M50 82h64M50 94h84M50 106h72M50 118h90M50 130h58" />
    </g>

    <!-- передний лист -->
    <g transform="rotate(3 130 100)">
      <rect class="sheet" x="66" y="14" width="128" height="166" rx="6" />
      <path class="ink strong line" d="M82 36h56" />
      <rect class="marker" x="80" y="50" width="92" height="11" rx="2" />
      <path class="ink line" d="M82 56h86M82 70h96M82 84h62" />
      <path class="rule" d="M82 102h96" />
      <!-- декоративные квадратики для галочек у списка задач -->
      <g class="boxes">
        <rect x="82" y="115" width="10" height="10" rx="2.5" />
        <rect x="82" y="135" width="10" height="10" rx="2.5" />
        <rect x="82" y="155" width="10" height="10" rx="2.5" />
      </g>
      <path class="check" d="m84 120 2.5 2.5 6-7" />
      <path class="ink line" d="M102 120h68M102 140h52M102 160h60" />
    </g>
  </svg>
</template>

<script setup>
defineProps({
  animated: { type: Boolean, default: false },
})
</script>