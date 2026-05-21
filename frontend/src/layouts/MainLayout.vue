<template>
  <q-layout view="hHh lpR fFf">
    <q-header bordered class="bg-white text-grey-10">
      <q-toolbar class="q-px-lg">
        <q-toolbar-title class="row items-baseline q-gutter-sm">
          <span class="text-weight-bold">Article Desk</span>
          <span class="text-caption text-grey-6">— SEO QA &amp; Publish Pipeline</span>
        </q-toolbar-title>

        <q-btn
          flat
          dense
          no-caps
          icon-right="open_in_new"
          color="grey-7"
          label="API docs"
          type="a"
          href="/docs"
          target="_blank"
        />
      </q-toolbar>
    </q-header>

    <q-page-container>
      <router-view />
    </q-page-container>
  </q-layout>
</template>

<script setup>
</script>