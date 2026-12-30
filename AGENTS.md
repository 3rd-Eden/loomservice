# Loom Service · Beta C45PRO print library

For changes to these designs, edit the model in Design and run ./Rebuild.command from this folder. This updates individual STLs, all affected plates, docs/index.html and manifest.json together. Keep the existing paths stable. Verify with ./Rebuild.command --check. Use Design/catalog.py for new plate recipes. Update the assembly guide and any affected illustrations when the design changes. The historical files in Archive.noindex are independent of this build.

Use docs/Print, docs/Parts and docs/Guides for the public library. The source for docs/index.html is Design/library.html. The Markdown files under docs/Guides generate the matching HTML guides. Edit the shared navigation in Design/navigation.html and the site theme in docs/site.css and docs/guide.css. The tape, concept and logo pages come from Design/pages. Run ./Rebuild.command after each site change. Keep personal Studio projects in bambulabs out of Git.
