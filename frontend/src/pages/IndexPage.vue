<template>
  <q-page>
    <div class="page-shell q-mx-auto q-px-md q-py-lg">
      <div class="row q-col-gutter-md items-stretch q-mb-md">
        <div class="col-12 col-md-7">
          <q-input
            v-model="docId"
            outlined
            label="Google Doc ID or URL"
            hint="Paste the doc URL or just the ID between /d/ and /edit"
            :disable="store.loading"
            class="input-tall"
            @keyup.enter="onExtract"
          >
            <template v-if="docId" #append>
              <q-icon name="close" class="cursor-pointer" @click="docId = ''" />
            </template>
          </q-input>
        </div>

        <div class="col-12 col-md-3">
          <q-input
            v-model="clientDomain"
            outlined
            label="Client domain"
            placeholder="andar.com"
            :disable="store.loading"
            class="input-tall"
          />
        </div>

        <div class="col-12 col-md-2">
          <q-btn
            color="primary"
            class="full-width input-tall"
            :loading="store.loading"
            :disable="!docId"
            label="Extract"
            icon-right="arrow_forward"
            @click="onExtract"
          />
        </div>
      </div>

      <div v-if="recent.length && !store.hasArticle" class="q-mb-lg">
        <div class="text-overline text-grey-7 q-mb-xs">Recent</div>
        <div class="row q-gutter-sm items-center">
          <q-chip
            v-for="entry in recent"
            :key="entry.docId"
            clickable
            removable
            color="grey-3"
            text-color="grey-10"
            @click="useRecent(entry)"
            @remove="onRemoveRecent(entry.docId)"
          >
            <q-icon name="description" class="q-mr-xs" />
            <span class="text-mono">{{ entry.docId.slice(0, 16) }}…</span>
            <span v-if="entry.clientDomain" class="text-grey-7 q-ml-sm">
              · {{ entry.clientDomain }}
            </span>
          </q-chip>
        </div>
      </div>

      <q-banner v-if="store.error" class="bg-red-1 text-red-9 q-mb-md" rounded-borders>
        <template #avatar><q-icon name="error" color="negative" /></template>
        {{ store.error }}
      </q-banner>

      <div v-if="store.loading" class="empty-shell text-center">
        <q-spinner-dots size="48px" color="primary" />
        <div class="text-grey-7 q-mt-md">Fetching and analysing article…</div>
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

      <div v-else class="empty-shell">
        <div class="text-center q-mb-xl">
          <q-icon name="article" size="64px" color="grey-5" />
          <div class="text-h6 text-grey-8 q-mt-md">Paste a Google Doc to begin</div>
          <div class="text-body2 text-grey-6 q-mt-xs">
            The doc must be shared as “Anyone with the link can view”.
          </div>
        </div>

        <div class="row q-col-gutter-md">
          <div v-for="step in steps" :key="step.title" class="col-12 col-sm-4">
            <q-card flat bordered class="step-card full-height">
              <q-card-section>
                <q-icon :name="step.icon" size="28px" color="primary" />
                <div class="text-subtitle1 text-weight-medium q-mt-sm">{{ step.title }}</div>
                <div class="text-body2 text-grey-7 q-mt-xs">{{ step.body }}</div>
              </q-card-section>
            </q-card>
          </div>
        </div>

        <q-card flat bordered class="q-mt-md checks-card">
          <q-card-section>
            <div class="text-overline text-grey-7">What gets checked</div>
            <div class="row q-col-gutter-sm q-mt-xs">
              <div v-for="check in checkList" :key="check" class="col-12 col-sm-6 col-md-4">
                <div class="row items-center no-wrap">
                  <q-icon name="check_circle" color="positive" size="18px" class="q-mr-sm" />
                  <span class="text-body2">{{ check }}</span>
                </div>
              </div>
            </div>
          </q-card-section>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useArticleStore } from 'src/stores/article-store'
import { loadRecent, pushRecent, removeRecent } from 'src/utils/recent-docs'
import MetaFields from 'src/components/MetaFields.vue'
import ArticlePreview from 'src/components/ArticlePreview.vue'
import ChecksPanel from 'src/components/ChecksPanel.vue'
import ImagesPanel from 'src/components/ImagesPanel.vue'
import LinksPanel from 'src/components/LinksPanel.vue'
import PublishBar from 'src/components/PublishBar.vue'

const store = useArticleStore()
const docId = ref('')
const clientDomain = ref('')
const recent = ref([])

const steps = [
  { icon: 'link', title: 'Paste & extract', body: 'Drop a Google Doc URL — we parse content, images, links, and meta fields.' },
  { icon: 'rule', title: 'Review QA', body: 'See pass / warn / fail across nine SEO rules at a glance.' },
  { icon: 'rocket_launch', title: 'Publish', body: 'Push as a draft to WordPress or Shopify once the article is clean.' },
]

const checkList = [
  'Meta title length',
  'Meta description length',
  'Heading structure',
  'Word count',
  'Image count',
  'Images on Google Drive',
  'Images publicly shared',
  'Image alt tags',
  'Product link density',
]

onMounted(() => {
  recent.value = loadRecent()
})

function parseDocId (input) {
  const m = input.match(/\/document\/d\/([a-zA-Z0-9_-]+)/)
  return m ? m[1] : input.trim()
}

async function onExtract () {
  const id = parseDocId(docId.value)
  if (!id) return
  await store.extract(id, clientDomain.value || null)
  if (!store.error) {
    recent.value = pushRecent(id, clientDomain.value)
  }
}

function useRecent (entry) {
  docId.value = entry.docId
  clientDomain.value = entry.clientDomain
  onExtract()
}

function onRemoveRecent (id) {
  recent.value = removeRecent(id)
}
</script>

<style scoped>
.page-shell { max-width: 1400px; }
.input-tall :deep(.q-field__control),
.input-tall.q-btn { height: 48px; }
.input-tall :deep(.q-field__marginal) { height: 48px; }

.empty-shell {
  padding: 64px 0;
  max-width: 920px;
  margin: 0 auto;
}

.step-card {
  border-radius: 8px;
  transition: border-color 0.15s;
}
.step-card:hover { border-color: var(--q-primary); }

.checks-card { border-radius: 8px; }

.text-mono {
  font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 12px;
}
</style>