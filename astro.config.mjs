// @ts-check
import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import sitemap from '@astrojs/sitemap';
import cloudflare from '@astrojs/cloudflare';
import { visit } from 'unist-util-visit';
import { toString } from 'mdast-util-to-string';

const escapeAttr = s => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');

// Markdown paragraphs that are just a bare YouTube URL become responsive
// embeds. Content stays a plain URL (easy for the CMS and the converter);
// presentation happens here. Styles: .video-embed in global.css.
function remarkYouTubeEmbed() {
  const ytId = url =>
    url.match(/^https?:\/\/(?:www\.)?(?:youtube\.com\/(?:watch\?v=|embed\/)|youtu\.be\/)([\w-]{6,20})/)?.[1];
  return tree => {
    visit(tree, 'paragraph', node => {
      if (node.children.length !== 1) return;
      const child = node.children[0];
      const url = child.type === 'link' ? child.url
        : child.type === 'text' ? child.value.trim() : '';
      const id = url && !/\s/.test(url) ? ytId(url) : undefined;
      if (!id) return;
      // `[Some title](youtube-url)` names the iframe for screen readers;
      // a bare URL falls back to the generic title
      const text = child.type === 'link' ? toString(child).trim() : '';
      const title = text && text !== url ? escapeAttr(text) : 'YouTube video';
      node.type = 'html';
      node.children = undefined;
      node.value =
        `<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/${id}" ` +
        `title="${title}" loading="lazy" allowfullscreen ` +
        `allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>`;
    });
  };
}

// GFM task-list checkboxes (`- [ ] text`) render as a bare, disabled
// <input type="checkbox"> with no <label>, which axe/WCAG 4.1.2 flags as an
// unnamed form field even though the checkbox is disabled. Wrap the
// checkbox and its inline text in a <label> so it has an accessible name,
// stopping before any block-level continuation content (nested lists, etc).
function rehypeTaskListLabel() {
  const blockTags = new Set(['ul', 'ol', 'p', 'div', 'pre', 'blockquote', 'table']);
  return tree => {
    visit(tree, 'element', node => {
      if (node.tagName !== 'li') return;
      const className = node.properties?.className;
      if (!Array.isArray(className) || !className.includes('task-list-item')) return;
      const checkboxIndex = node.children.findIndex(
        c => c.type === 'element' && c.tagName === 'input' && c.properties?.type === 'checkbox'
      );
      if (checkboxIndex === -1) return;
      let end = checkboxIndex;
      while (end < node.children.length && !(node.children[end].type === 'element' && blockTags.has(node.children[end].tagName))) {
        end++;
      }
      const label = { type: 'element', tagName: 'label', properties: {}, children: node.children.slice(checkboxIndex, end) };
      node.children = [...node.children.slice(0, checkboxIndex), label, ...node.children.slice(end)];
    });
  };
}

// MakeFashion Edu season pages are long photo galleries written as plain
// Markdown images; defer offscreen ones so a 28-photo page doesn't load
// everything up front. Scoped to that collection so other pages render as before.
function rehypeLazyMfeduImages() {
  return (tree, file) => {
    if (!file.path?.includes('/src/content/mfedu/')) return;
    visit(tree, 'element', node => {
      if (node.tagName !== 'img') return;
      node.properties.loading ??= 'lazy';
      node.properties.decoding ??= 'async';
    });
  };
}

// https://astro.build/config
export default defineConfig({
	markdown: {
		// Astro 7 defaults to its native Sätteri pipeline, which runs neither
		// remark nor rehype plugins. Stay on unified() so remarkYouTubeEmbed
		// (video embeds) and rehypeTaskListLabel (WCAG 4.1.2 task-list labels)
		// above keep working — without it both fail silently, reverting embeds
		// to bare URLs and reintroducing the axe violation. Porting them to
		// Sätteri MDAST/HAST plugins is a separate, reviewable change.
		processor: unified(),
		remarkPlugins: [remarkYouTubeEmbed],
		rehypePlugins: [rehypeTaskListLabel, rehypeLazyMfeduImages],
	},
	// Astro 7 changed the default to 'jsx', which strips whitespace between
	// inline elements (`<span>hello</span><em>world</em>` renders "helloworld").
	// `true` keeps Astro 6's HTML-aware compression, so migrated prose spacing
	// is unchanged.
	compressHTML: true,
	// Emits /sitemap-index.xml + /sitemap-0.xml for search engines and other
	// crawlers. Needs `site` (set below) to build absolute URLs. The 404 page
	// is excluded: it is a real built page, but listing it would invite
	// crawlers to index a soft-404.
	integrations: [
		sitemap({
			// The School-Lyceum 38 page is unlinked on purpose: shared by address only.
			filter: page => page !== 'https://steamhead.space/404/'
				&& page !== 'https://steamhead.space/pando/card-exchange/about-steamhead/',
		}),
	],
	// Deploys as a Cloudflare Worker (see wrangler.jsonc, which points its
	// `main` at this adapter's server entrypoint). Pages are prerendered
	// static by default; the Worker serves them via the ASSETS binding.
	adapter: cloudflare(),
	// Final production domain — used for canonical URLs, sitemap, and RSS.
	// The site is built/reviewed on workers.dev first; this points at where
	// it will ultimately live.
	site: 'https://steamhead.space',
});
