import { api } from 'boot/axios'

export async function extractArticle (docId, clientDomain) {
  const { data } = await api.post('/api/articles/extract', {
    doc_id: docId,
    client_domain: clientDomain || null,
  })
  return data
}

export async function publishArticle ({ platform, articleTitle, metaTitle, metaDescription, bodyHtml }) {
  const { data } = await api.post('/api/articles/publish', {
    platform,
    article_title: articleTitle,
    meta_title: metaTitle,
    meta_description: metaDescription,
    body_html: bodyHtml,
  })
  return data
}