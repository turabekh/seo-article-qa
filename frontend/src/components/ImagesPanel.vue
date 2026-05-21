<template>
  <q-card flat bordered>
    <q-card-section>
      <div class="text-overline text-grey-7 q-mb-sm">
        Images <span class="text-grey-6">({{ images.length }})</span>
      </div>
      <div v-if="images.length === 0" class="text-grey-6 text-caption">No images detected.</div>
      <div v-else class="row q-col-gutter-sm">
        <div v-for="(img, i) in images" :key="i" class="col-6 col-sm-4">
          <q-card flat bordered>
            <q-img
              :src="img.direct_url"
              :ratio="1"
              spinner-color="primary"
              no-spinner
            >
              <template #error>
                <div class="absolute-full flex flex-center bg-grey-3 text-grey-7 text-caption">
                  no preview
                </div>
              </template>
            </q-img>
            <q-card-section class="q-pa-sm">
              <div class="text-caption ellipsis-2-lines">
                {{ img.alt || '— missing alt —' }}
              </div>
              <q-badge :color="badgeColor(img.public)" class="q-mt-xs">
                {{ badgeLabel(img.public) }}
              </q-badge>
            </q-card-section>
          </q-card>
        </div>
      </div>
    </q-card-section>
  </q-card>
</template>

<script setup>
import { computed } from 'vue'
import { useArticleStore } from 'src/stores/article-store'

const store = useArticleStore()
const images = computed(() => store.article?.images || [])

function badgeColor (pub) {
  if (pub === true) return 'positive'
  if (pub === false) return 'negative'
  return 'warning'
}
function badgeLabel (pub) {
  if (pub === true) return 'Public'
  if (pub === false) return 'Private'
  return 'Unknown'
}
</script>

<style scoped>
.ellipsis-2-lines {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  word-break: break-word;
}
</style>