import { defineStore } from 'pinia'
import { extractArticle, publishArticle } from 'src/api/articles'

export const useArticleStore = defineStore('article', {
  state: () => ({
    docId: '',
    clientDomain: '',
    article: null,
    checks: [],
    loading: false,
    error: null,
    publishing: false,
    publishResult: null,
  }),

  getters: {
    hasArticle: (s) => s.article !== null,
    failingChecks: (s) => s.checks.filter((c) => c.status === 'fail'),
    warningChecks: (s) => s.checks.filter((c) => c.status === 'warn'),
    passingChecks: (s) => s.checks.filter((c) => c.status === 'pass'),
    canPublish: (s) => s.article !== null && s.checks.filter((c) => c.status === 'fail').length === 0,
  },

  actions: {
    async extract (docId, clientDomain) {
      this.loading = true
      this.error = null
      this.publishResult = null
      try {
        const data = await extractArticle(docId, clientDomain)
        this.docId = data.doc_id
        this.clientDomain = data.client_domain
        this.article = data.article
        this.checks = data.checks
      } catch (e) {
        this.error = e.response?.data?.detail || e.message || 'Extraction failed'
        this.article = null
        this.checks = []
      } finally {
        this.loading = false
      }
    },

    updateMetaTitle (v) { if (this.article) this.article.meta_title = v },
    updateMetaDescription (v) { if (this.article) this.article.meta_description = v },
    updateArticleTitle (v) { if (this.article) this.article.article_title = v },

    async publish (platform) {
      if (!this.article) return
      this.publishing = true
      this.publishResult = null
      try {
        this.publishResult = await publishArticle({
          platform,
          articleTitle: this.article.article_title,
          metaTitle: this.article.meta_title,
          metaDescription: this.article.meta_description,
          bodyHtml: this.article.body_html,
        })
      } catch (e) {
        this.error = e.response?.data?.detail || e.message || 'Publish failed'
      } finally {
        this.publishing = false
      }
    },

    reset () {
      this.docId = ''
      this.article = null
      this.checks = []
      this.error = null
      this.publishResult = null
    },
  },
})