<template>
    <div id="app" class="app-shell">
        <AppHeader v-if="!hideHeader" />

        <div class="page-content" :class="{ 'no-header': hideHeader }">
            <router-view />
        </div>
    </div>
</template>

<script>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppHeader from './components/appHeader.vue'

export default {
    name: 'App',
    components: {
        AppHeader,
    },
    setup() {
        const route = useRoute()
        const hideHeader = computed(() => Boolean(route.meta.hideHeader))

        return {
            hideHeader
        }
    }
}
</script>

<style>
*,
*::before,
*::after {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

html,
body,
#app {
    min-height: 100%;
    height: auto !important;
    overflow-x: clip;
    overflow-y: auto !important;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
    background-color: #f2f4f5;
    color: #002f34;
}

.app-shell {
    position: relative;
    width: 100%;
    min-height: 100vh;
}

.page-content {
    padding-top: 72px;
}

.page-content.no-header {
    padding-top: 0;
}

@media (max-width: 600px) {
    .page-content {
        padding-top: 64px;
    }

    .page-content.no-header {
        padding-top: 0;
    }
}
</style>
