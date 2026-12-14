import Explorer from "@/components/explorer";
import LocalError from "@/components/local-error";
import { loadLocal, storiesRoot } from "@/lib/local-stories";

export default async function Page() {
  const dir = storiesRoot();
  // `pnpm editor`: read the files again on every request, and allow saving.
  if (process.env.STORIES_EDITOR) {
    const { connection } = await import("next/server");
    await connection();
    const local = await loadLocal(dir);
    if (!local.ok) return <LocalError dir={local.dir} error={local.error} />;
    return (
      <Explorer
        catalog={local.catalog}
        local={{ dir: local.dir, changed: local.changed }}
      />
    );
  }
  // The published site: the YAML as it is when the site is built.
  const stories = await loadLocal(dir);
  if (!stories.ok) throw new Error(stories.error);
  return <Explorer catalog={stories.catalog} />;
}
