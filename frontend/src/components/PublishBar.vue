<template>
  <q-card class="bg-grey-10 text-white">
    <q-card-section>
      <div class="row items-center q-col-gutter-md">
        <div class="col-12 col-sm">
          <div class="text-caption text-grey-4">
            <span class="text-positive">{{ store.passingChecks.length }} passing</span> ·
            <span class="text-warning">{{ store.warningChecks.length }} warning</span> ·
            <span class="text-negative">{{ store.failingChecks.length }} failing</span>
          </div>
          <div class="text-caption text-grey-5 q-mt-xs">
            {{ store.canPublish ? 'Ready to publish.' : 'Resolve failures before publishing.' }}
          </div>
        </div>
        <div class="col-12 col-sm-auto">
          <q-select
            v-model="platform"
            :options="platforms"
            outlined
            dense
            dark
            label="Platform"
            class="q-mr-sm"
            style="min-width: 140px; display: inline-block;"
          />
          <q-btn outline color="white" label="Download HTML" class="q-mr-sm" @click="onDownload" />
          <q-btn
            color="negative"
            label="Publish →"
            :loading="store.publishing"
            :disable="!store.canPublish"
            @click="onPublish"
          />
        </div>
      </div>
    </q-card-section>

    <q-card-section v-if="store.publishResult" class="bg-grey-9 q-pt-sm">
      <div class="text-caption text-positive">
        ✓ Sent to {{ store.publishResult.platform }} — post id {{ store.publishResult.post_id }} ({{ store.publishResult.status }})
      </div>
    </q-card-section>
  </q-card>
</template>

<script setup>
import { ref } from 'vue'
import { useArticleStore } from 'src/stores/article-store'

const store = useArticleStore()
const platform = ref('wordpress')
const platforms = ['wordpress', 'shopify']

async function onPublish () {
  await store.publish(platform.value)
}

function onDownload () {
  const blob = new Blob([store.article.body_html], { type: 'text/html' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = 'article.html'
  a.click()
  URL.revokeObjectURL(a.href)
}
</script>