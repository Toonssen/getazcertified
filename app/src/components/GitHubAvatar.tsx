/**
 * GitHubAvatar — a user's GitHub avatar, or their initial when there is none.
 *
 * Only images from avatars.githubusercontent.com are shown: that host is the only one the CSP allows (the old
 * github.com/<user>.png fallback redirects to it, which the CSP would block).
 */

import { cn } from "@/lib/utils";

const AVATAR_HOST = "https://avatars.githubusercontent.com/";

export function githubAvatarSrc(url: string | null | undefined): string | null {
  return typeof url === "string" && url.startsWith(AVATAR_HOST) ? url : null;
}

export function GitHubAvatar({
  url,
  username,
  className,
  alt = "",
}: {
  url: string | null | undefined;
  username: string;
  className?: string;
  alt?: string;
}) {
  const src = githubAvatarSrc(url);
  if (src) {
    // eslint-disable-next-line @next/next/no-img-element
    return <img src={src} alt={alt} loading="lazy" className={cn("rounded-full shrink-0", className)} />;
  }
  return (
    <span
      role={alt ? "img" : undefined}
      aria-label={alt || undefined}
      aria-hidden={alt ? undefined : true}
      className={cn(
        "rounded-full shrink-0 bg-primary-soft text-primary font-bold flex items-center justify-center text-xs",
        className,
      )}
    >
      {(username[0] ?? "?").toUpperCase()}
    </span>
  );
}
