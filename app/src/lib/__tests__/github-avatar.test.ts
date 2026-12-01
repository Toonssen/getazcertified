import { describe, expect, it } from "vitest";
import { githubAvatarSrc } from "@/components/GitHubAvatar";

describe("githubAvatarSrc", () => {
  it("keeps GitHub avatar URLs (the only image host the CSP allows)", () => {
    expect(githubAvatarSrc("https://avatars.githubusercontent.com/u/1?v=4")).toBe(
      "https://avatars.githubusercontent.com/u/1?v=4",
    );
  });

  it("drops anything else, so the caller shows an initial instead", () => {
    for (const url of [
      undefined,
      null,
      "",
      "https://github.com/alice.png",
      "http://avatars.githubusercontent.com/u/1",
      "https://avatars.githubusercontent.com.evil.example/u/1",
    ]) {
      expect(githubAvatarSrc(url)).toBeNull();
    }
  });
});
