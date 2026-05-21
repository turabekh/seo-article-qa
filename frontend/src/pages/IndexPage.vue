<template>
  <q-page class="q-pa-lg">
    <div class="row q-col-gutter-md items-end q-mb-lg">
      <div class="col-12 col-md-7">
        <q-input
          v-model="docId"
          outlined
          dense
          label="Google Doc ID or URL"
          hint="Paste the doc URL or just the ID between /d/ and /edit"
          :disable="store.loading"
          @keyup.enter="onExtract"
        />
      </div>
      <div class="col-12 col-md-3">
        <q-input
          v-model="clientDomain"
          outlined
          dense
          label="Client domain"
          placeholder="andar.com"
          :disable="store.loading"
        />
      </div>
      <div class="col-12 col-md-2">
        <q-btn
          color="primary"
          class="full-width"
          :loading="store.loading"
          :disable="!docId"
          label="Extract"
          @click="onExtract"
        />
      </div>
    </div>

    <q-banner v-if="store.error" class="bg-red-1 text-red-9 q-mb-md" rounded>
      {{ store.error }}
    </q-banner>

    <div v-if="store.loading" class="text-center q-pa-xl">
      <q-spinner size="48px" color="primary" />
      <div class="text-grey-7 q-mt-sm">Fetching and analysing article…</div>
    </div>

    <div v-else-if="store.hasArticle" class="row q-col-gutter-lg">
      <div class="col-12 col-md-7">
        <MetaFields />
        <ArticlePreview class="q-mt-lg" />
      </div>
      <div class="col-12 col-md-5">
        <ChecksPanel />
        <ImagesPanel class="q-mt-lg" />
        <LinksPanel class="q-mt-lg" />
        <PublishBar class="q-mt-lg" />
      </div>
    </div>

    <div v-else class="text-center text-grey-6 q-pa-xl">
      Paste a Google Doc ID above to get started.
    </div>
  </q-page>
</template>

<script setup>
import { ref } from 'vue'
import { useArticleStore } from 'src/stores/article-store'
import MetaFields from 'src/components/MetaFields.vue'
import ArticlePreview from 'src/components/ArticlePreview.vue'
import ChecksPanel from 'src/components/ChecksPanel.vue'
import ImagesPanel from 'src/components/ImagesPanel.vue'
import LinksPanel from 'src/components/LinksPanel.vue'
import PublishBar from 'src/components/PublishBar.vue'

const store = useArticleStore()
const docId = ref('')
const clientDomain = ref('')

function parseDocId (input) {
  const m = input.match(/\/document\/d\/([a-zA-Z0-9_-]+)/)
  return m ? m[1] : input.trim()
}

async function onExtract () {
  const id = parseDocId(docId.value)
  await store.extract(id, clientDomain.value || null)
}
</script>