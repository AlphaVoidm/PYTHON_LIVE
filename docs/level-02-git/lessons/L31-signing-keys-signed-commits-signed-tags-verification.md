# Signing: keys, signed commits, signed tags, verification

> Git is cryptographically secure, but it's not foolproof. If you're taking work from others on the internet and
> want to verify that commits are actually from a trusted source, Git has a few ways to sign and verify work using
> GPG. (PG p. 236)

That first clause is the one people misread. Every Git object is named by the hash of its content (L36), so nobody
can change a commit without changing its name. What a hash cannot tell you is **who made it** — anyone can write
`Author: Linus Torvalds <torvalds@linux-foundation.org>` into a commit and push it to their own fork. Signing adds
the missing half: a cryptographic claim about the author, checkable by anyone holding the right public key.

This lesson follows PG's pages 236–239. One environment note up front, because it affects every transcript below:
**`gpg` is not installed in the environment where these were reproduced.** Git 2.39's SSH signing backend
(`gpg.format = ssh`) uses the same signature machinery with OpenSSH keys instead, so every command, flag, format
placeholder and failure mode below is exercised for real — with `gpg: Good signature from …` reading
`Good "git" signature for …` instead. Where the two backends genuinely differ, I say so.

## 1. The key first

> First of all, if you want to sign anything you need to get GPG configured and your personal key installed. (p. 236)

> If you don't have a key installed, you can generate one with `gpg --gen-key`. (p. 236)

With the SSH backend the equivalent is a key pair you probably already have for GitHub (L27):

```bash
$ ssh-keygen -t ed25519 -f key -N '' -C 'ann@example.com'
$ ls
key  key.pub
```

Then tell Git which key signs, and which backend reads it:

```bash
$ git config gpg.format ssh
$ git config user.signingkey /tmp/vc/sign/key.pub
```

> Once you have a private key to sign with, you can configure Git to use it for signing things by setting the
> `user.signingkey` config setting. … Now Git will use your key by default to sign tags and commits if you want.
> (p. 236)

PG passes a key **ID** (`git config --global user.signingkey 0A46826A!`); the SSH backend wants the **path to the
public key file**. The trailing `!` in PG's example is GPG-specific: it forces a subkey to be used as if it were the
primary key (L31 is a lesson in reading the small punctuation of config values).

## 2. Signed tags: `-s` instead of `-a`

> If you have a GPG private key set up, you can now use it to sign new tags. All you have to do is use `-s` instead
> of `-a` (p. 236)

```bash
$ git tag -s v1.0 -m 'my signed 1.0 tag'
```

A signed tag is an **annotated tag object with a signature block appended**. `git show` prints the tag header, the
message, and then the armour:

```bash
$ git cat-file -p v1.0
object 8c0919148a1f816207fa9e2cacbeda402496d633
type commit
tag v1.0
tagger Ann <ann@example.com> 1798638860 +0000

my signed 1.0 tag
-----BEGIN SSH SIGNATURE-----
U1NIU0lHAAAAAQAAADMAAAALc3NoLWVkMjU1MTkAAAAghUvxKXi67Fw1OaIxVaAiFFdr88
```

PG's page 237 shows the GPG equivalent, `-----BEGIN PGP SIGNATURE-----` followed by a `Version: GnuPG v1` header and
the base64 body, then the commit the tag points at. The shape is identical because the tag object is a text file
with a signature stapled on — which is also why a lightweight tag (L08) can never be signed: it is just a ref.

The passphrase prompt PG prints (`You need a passphrase to unlock the secret key for user: "Ben Straub
<ben@straub.cc>"`) is GPG's, and it appears before the tag object is written. My key has no passphrase, so there is
nothing to unlock — in a real setup you would see the pinentry dialog here.

## 3. Verifying a tag

> To verify a signed tag, you use `git tag -v <tag-name>`. This command uses GPG to verify the signature. You need
> the signer's public key in your keyring for this to work properly (p. 237)

```bash
$ git tag -v v1.0
Good "git" signature for ann@example.com with ED25519 key SHA256:wzXVlkn1+dtioKX9kHskTlMwArrpAsYh3GFpw6ZFaLg
object 8c0919148a1f816207fa9e2cacbeda402496d633
type commit
tag v1.0
tagger Ann <ann@example.com> 1798638860 +0000

my signed 1.0 tag
```

Compare PG's page 237: `gpg: Signature made Wed Sep 13 02:08:25 2006 PDT using DSA key ID F3119B9A`,
`gpg: Good signature from "Junio Hamano <junkio@cox.net>"`, `gpg: aka …`, then the `Primary key fingerprint:` line.
Same information, different backend: which key, whose, and a fingerprint you can compare out of band.

Two failure modes, both reproducible:

**No signature at all** — verify a plain annotated tag:

```bash
$ git tag -a v0.9 -m 'unsigned'
$ git tag -v v0.9
unsigned
error: no signature found
```

**A signature that does not match its content.** This is the property worth feeling rather than reading: take a
signed tag object, edit one byte of the message, keep the signature, and give the result a name.

```bash
$ git cat-file -p v1.0 > tag.txt      # edit the message line, rehash as a tag object
$ git update-ref refs/tags/v1.0-tampered $(git hash-object -t tag -w --literally tag.txt)
$ git tag -v v1.0-tampered
Could not verify signature.
Signature verification failed: incorrect signature
```

Exit status 1, and the original tag still verifies. The signature covers the tag object's bytes; change the bytes and
the claim dies. That is the whole idea, and it is why `git tag -v` matters before you build a release from a tag
(L26).

PG shows the third case — a valid signature from a key you do not have:

> If you don't have the signer's public key, you get something like this instead: (p. 237)

```
gpg: Can't check signature: public key not found
error: could not verify the tag 'v1.4.2.1'
```

Verification is not magic: it needs the public key locally, and "could not check" is not "is fine".

## 4. Signed commits

> In more recent versions of Git (v1.7.9 and above), you can now also sign individual commits. If you're interested
> in signing commits directly instead of just the tags, all you need to do is add a `-S` to your `git commit`
> command. (p. 238)

```bash
$ git commit -S -m 'Signed commit'
[main 8c09191] Signed commit
 1 file changed, 1 insertion(+)
 create mode 100644 b.txt
```

`-S` writes a `gpgsig` header into the commit object before the message. That is all a "signed commit" is: a normal
commit with an extra field holding the signature over the rest of the object. Note that `-s` and `-S` differ only in
case and mean completely different things — `-s` signs a tag, `-S` signs a commit, and on `git commit` `-s` is the
*sign-off* trailer (L25), a human promise with no cryptography behind it at all.

Reading signatures back:

> To see and verify these signatures, there is also a `--show-signature` option to `git log`. (p. 238)

```bash
$ git log --show-signature -1
commit 8c0919148a1f816207fa9e2cacbeda402496d633
Good "git" signature for ann@example.com with ED25519 key SHA256:wzXVlkn1+dtioKX9kHskTlMwArrpAsYh3GFpw6ZFaLg
Author: Ann <ann@example.com>
Date:   Wed Dec 30 13:54:17 2026 +0000

    Signed commit
```

PG's page 238 prints `gpg: Signature made …` / `gpg: Good signature from "Scott Chacon (Git signing key)
<schacon@gmail.com>"` in the same position, immediately under the `commit` line.

### The `%G?` column

> Additionally, you can configure `git log` to check any signatures it finds and list them in its output with the
> `%G?` format. (p. 238)

```bash
$ git log --pretty="format:%h %G? %aN %s"
ce5db05 G Ann auto signed
34bb7e6 G Ann Merge branch 'topic'
9f991a2 G Ann main work
2886d81 G Ann topic work
8c09191 G Ann Signed commit
2fb08af N Ann first
```

> Here we can see that only the latest commit is signed and valid and the previous commits are not. (p. 238)

The values you will meet:

| `%G?` | Meaning |
| --- | --- |
| `G` | good signature, trusted |
| `B` | bad signature — the content does not match |
| `U` | good signature, but the key is not trusted / no principal matched |
| `N` | no signature |
| `E` | could not be checked (missing key, missing config) |

`N` is the honest and by far the most common value: signing has to be opted into per repository or per commit, so
most history in the world is unsigned (L27's GitHub UI shows the same distinction as its `Verified` badge).

## 5. Signature-gated merging

> In Git 1.8.3 and later, `git merge` and `git pull` can be told to inspect and reject when merging a commit that
> does not carry a trusted GPG signature with the `--verify-signatures` command. If you use this option when merging a
> branch and it contains commits that are not signed and valid, the merge will not work. (p. 238)

```bash
$ git merge --verify-signatures nsigned
fatal: Commit 2d027bb does not have a GPG signature.
```

Exit status 128, nothing merged. PG's page 239 prints the same fatal for commit `ab06180`.

> If the merge contains only valid signed commits, the merge command will show you all the signatures it has checked
> and then move forward with the merge. (p. 239)

```bash
$ git merge --verify-signatures signed-branch
Commit 590cbf7 has a good GPG signature by ann@example.com
Updating 8c09191..590cbf7
Fast-forward
 s.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 s.txt
```

> You can also use the `-S` option with the `git merge` command to sign the resulting merge commit itself. The
> following example both verifies that every commit in the branch to be merged is signed and furthermore signs the
> resulting merge commit. (p. 239)

```bash
$ git merge --verify-signatures -S topic
Commit 2886d81 has a good GPG signature by ann@example.com
Merge made by the 'ort' strategy.
 t.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 t.txt
```

The difference from PG's transcript is the strategy name: `'recursive'` in 2014, `'ort'` since Git 2.34 (L13/L28).
And the merge commit really is signed:

```bash
$ git log --show-signature -1
commit 34bb7e67148ec305b834cfdf9e4706b5ef25308e
Good "git" signature for ann@example.com with ED25519 key SHA256:…
Merge: 9f991a2 2886d81
```

`--verify-signatures` only checks the **incoming** side — the commits you are about to pull into your branch. It says
nothing about your own commits, and it is not a substitute for reviewing the code (L21).

## 6. Make signing the default — and the team problem

> Signing tags and commits is great, but if you decide to use this in your normal workflow, you'll have to make sure
> that everyone on your team understands how to do so. This can be achieved by asking everyone working with the
> repository to run `git config --local commit.gpgsign true` to automatically have all of their commits in the
> repository signed by default. If you don't, you'll end up spending a lot of time helping people figure out how to
> rewrite their commits with signed versions. (p. 239)

```bash
$ git config commit.gpgsign true
$ git commit -m "auto signed"
$ git log --pretty="format:%h %G? %s" -1
ce5db05 G auto signed
```

> Make sure you understand GPG and the benefits of signing things before adopting this as part of your standard
> workflow. (p. 239)

That warning is well placed. Enforcing signatures turns a key-management problem into a build problem: lose the
key, your commits stop verifying; rotate it, and history keeps the old key; a CI runner without the signing key
cannot commit at all (L26). Signed history also cannot be rewritten without re-signing (L17), which is why signed
release tags are usually the *only* thing teams sign (L26's release process) while day-to-day commits stay `N`.

## 7. The SSH backend, and how it differs

Since this is what the transcripts above actually ran, the honest comparison — everything here is observable in the
repository, not a claim from either book:

- **Trust comes from a file, not a keyring.** `gpg.ssh.allowedSignersFile` lists `<principal> <public key>`. Without
  it, verification refuses outright:

  ```bash
  $ git log --show-signature -1
  error: gpg.ssh.allowedSignersFile needs to be configured and exist for ssh signature verification
  commit 8c0919148a1f816207fa9e2cacbeda402496d633
  No signature
  ```

  That is the nastiest failure mode in this lesson, because a *signed* commit reports itself as `No signature`.

- **The printed identity is your file's label, not the commit's author.** Rename the principal in the allowed-signers
  file and the same commit verifies as someone else:

  ```bash
  $ git log --show-signature -1
  Good "git" signature for mallory@example.com with ED25519 key SHA256:wzXVlkn…
  ```

  The key still has to match; the *name* is whatever your file says. With GPG the uid is baked into the key itself,
  so this particular confusion is not possible there.

- **An unknown key is `U`, not an error:**

  ```bash
  $ git -c user.signingkey=/tmp/vc/sign/other.pub commit -S --allow-empty -m "signed by an unknown key"
  $ git log --show-signature -1
  commit eccd5832fa920050d5fafea966c117017d51a18f
  Good "git" signature with ED25519 key SHA256:qILoH5s/EnScgljQcen8817JJXlbKeifjpAQHNeaCpw
  No principal matched.
  $ git log --pretty="format:%h %G? %s" -1
  eccd583 U signed by an unknown key
  ```

  Cryptographically fine, not trusted: `U`. Add that key to the file and the same commit becomes `G` — the signature
  did not change, the trust did.

- **Same flags, same placeholders.** `-s`, `-S`, `--show-signature`, `%G?`, `--verify-signatures`, `commit.gpgsign`,
  `user.signingkey` all behave as PG describes; only the backend's output text and the trust configuration differ.
- **What you give up:** SSH signatures are not understood by older Git (before 2.34), and GitHub's `Verified` badge
  accepts them only since 2022. If a tool in your chain parses signatures, check it before switching.

## 8. Limits and failure modes

- **A hash is not an identity.** Unsigned history proves integrity, not authorship (p. 236).
- **Verification needs the key locally** — `Can't check signature: public key not found` is a *gap in your knowledge*,
  not a pass (p. 237).
- **A bad signature exits non-zero**; script releases on `git tag -v` and check the status (p. 237, reproduced).
- **`-s` ≠ `-S` ≠ `git commit -s`**: tag, commit, sign-off trailer respectively.
- **`--verify-signatures` checks only the merged side** (p. 238), and it fails the merge rather than warning (p. 239).
- **Enforcement needs everyone on board** (p. 239); half a team signing produces history you cannot gate on.
- **Rewriting signed history invalidates the signatures** — amend, rebase and `filter-repo` all require re-signing
  (L17, L38).
- **The SSH backend turns missing configuration into "No signature"** on an actually-signed commit; check
  `gpg.ssh.allowedSignersFile` before concluding anything.

## 9. Check yourself

1. What does a commit hash guarantee, and what does it not guarantee?
2. Which flag signs a tag, and which signs a commit?
3. What is the difference between `git tag -a` and `git tag -s`?
4. What does `git tag -v` need in order to succeed, beyond the tag itself?
5. What does `%G?` show for an unsigned commit, a good one, and one signed by an untrusted key?
6. What does `git merge --verify-signatures` check, and what does it do when a commit fails?
7. What does adding `-S` to `git merge` do?
8. Why is `commit.gpgsign true` a team decision rather than a personal preference?
9. In the SSH backend, why can a genuinely signed commit report `No signature`?
10. Why do teams usually sign release tags rather than every commit?

### Answers

1. Integrity — the content is exactly as named; not who wrote it (p. 236).
2. `-s` for a tag (p. 236), `-S` for a commit (p. 238).
3. `-a` creates an annotated tag; `-s` creates one with a signature appended (p. 236).
4. The signer's public key — in your keyring for GPG, in the allowed-signers file for SSH (p. 237).
5. `N`, `G`, `U` (p. 238 and the reproduced transcript).
6. It inspects the incoming commits and aborts (`fatal: … does not have a GPG signature`) if any is not validly signed
   (pp. 238–239).
7. It signs the resulting merge commit as well as verifying the branch (p. 239).
8. Because a gate only works if every commit is signed; otherwise you spend the time rewriting history or making
   exceptions (p. 239).
9. Because the verification configuration is missing — no `gpg.ssh.allowedSignersFile` — so Git cannot check it.
10. Signing is per-object overhead plus key management, and rewritten history needs re-signing; the artefact people
    actually download and deploy is the tag (p. 239; L26).

## 10. Exercises

1. **Sign and verify.** Create a key, configure `gpg.format` and `user.signingkey`, make a signed commit and a signed
   tag, then verify both.
2. **Break it.** Edit a signed tag object's message, rehash it with `git hash-object -t tag -w --literally`, point a
   new ref at it, and record the exact failure and exit status.
3. **`%G?` audit.** Run `git log --pretty="format:%h %G? %s"` over a repository with mixed history and classify every
   value you see against the table in §4.
4. **Gate a merge.** Build a branch with one unsigned commit, try `git merge --verify-signatures`, then sign the
   commit (`git commit --amend -S`) and repeat.
5. **Trust vs signature.** Sign a commit with a second key, observe `U`, add that key to the allowed-signers file, and
   observe `G` without touching the commit.
6. **Enforcement.** Set `commit.gpgsign true` locally, then unset `user.signingkey` and try to commit; record the
   error. This is the failure your teammates will hit.
7. **Policy.** Write four sentences for a team of five: which objects must be signed, where the keys live, what CI
   does when verification fails, and what happens when a key is rotated.

## 11. Connections

- **L08** is tags: lightweight versus annotated, and why only annotated ones can carry a signature.
- **L17** is rebase, which rewrites commits and therefore invalidates their signatures.
- **L24** is distributed workflows, where a `--verify-signatures` gate is the practical part.
- **L25** is `git commit -s` (sign-off), which is not cryptography at all.
- **L26** is maintenance and releases, where `git tag -v` earns its keep.
- **L27** is GitHub's `Verified` badge, which is this machinery rendering in a web UI.
- **L36** is the object format: `gpgsig` is one more header in a commit, and the signature covers the object's bytes.
- **L38** is history rewriting, after which re-signing is mandatory.

## 12. Claims and where they come from

| Claim | Source | Evidence on that page |
| --- | --- | --- |
| Git is cryptographically secure but not foolproof | PG p. 236 | "Git is cryptographically secure, but it's not foolproof" |
| Signing exists to check a trusted source | PG p. 236 | "verify that commits are actually from a trusted source" |
| Signing uses GPG | PG p. 236 | "sign and verify work using GPG" |
| You need a key installed to sign | PG p. 236 | "if you want to sign anything you need to get GPG configured and your personal key installed" |
| Keys can be generated with gpg --gen-key | PG p. 236 | "you can generate one with gpg --gen-key" |
| user.signingkey selects the signing key | PG p. 236 | "setting the user.signingkey config setting" |
| A configured key is used by default | PG p. 236 | "Now Git will use your key by default to sign tags and commits" |
| -s signs a tag | PG p. 236 | "All you have to do is use -s instead of -a" |
| A signed tag asks for a passphrase | PG p. 236 | "You need a passphrase to unlock the secret key for" |
| git show displays the signature | PG p. 236 | "you can see your GPG signature attached to it" |
| Signed tags carry a PGP signature block | PG p. 237 | "-----BEGIN PGP SIGNATURE-----" |
| The tag points at a commit | PG p. 237 | "commit ca82a6dff817ec66f44342007202690a93763949" |
| Tags are verified with git tag -v | PG p. 237 | "To verify a signed tag, you use git tag -v <tag-name>" |
| Verification uses GPG | PG p. 237 | "This command uses GPG to verify the signature" |
| The signer's public key must be present | PG p. 237 | "You need the signer's public key in your keyring for this to work properly" |
| A good signature is reported with the uid | PG p. 237 | "gpg: Good signature from \"Junio C Hamano <junkio@cox.net>\"" |
| The fingerprint is printed | PG p. 237 | "Primary key fingerprint:" |
| A missing key prevents checking | PG p. 237 | "gpg: Can't check signature: public key not found" |
| A failed verification is an error | PG p. 237 | "error: could not verify the tag 'v1.4.2.1'" |
| Commits can be signed since Git 1.7.9 | PG p. 238 | "In more recent versions of Git (v1.7.9 and above), you can now also sign individual commits" |
| -S on commit signs it | PG p. 238 | "all you need to do is add a -S to your git commit command" |
| --show-signature shows the result in log | PG p. 238 | "there is also a --show-signature option to git log" |
| %G? prints signature status | PG p. 238 | "check any signatures it finds and list them in its output with the %G? format" |
| The format shows per-commit validity | PG p. 238 | "5c3386c G Scott Chacon Signed commit" |
| Unsigned commits show N | PG p. 238 | "ca82a6d N Scott Chacon Change the version number" |
| Only the latest commit was signed | PG p. 238 | "only the latest commit is signed and valid and the previous commits are not" |
| merge can reject unsigned commits | PG p. 238 | "can be told to inspect and reject when merging a commit that does not carry a trusted GPG signature" |
| That option is --verify-signatures | PG p. 238 | "with the --verify-signatures command" |
| An unsigned commit fails the merge | PG p. 238 | "If you use this option when merging a branch and it contains commits that are not signed and valid, the merge will not work" |
| The failure is fatal | PG p. 239 | "fatal: Commit ab06180 does not have a GPG signature." |
| A signed branch reports each checked signature | PG p. 239 | "the merge command will show you all the signatures it has checked and then move forward with the merge" |
| -S signs the merge commit too | PG p. 239 | "You can also use the -S option with the git merge command to sign the resulting merge commit itself" |
| The combined form verifies and signs | PG p. 239 | "both verifies that every commit in the branch to be merged is signed and furthermore signs the resulting merge commit" |
| commit.gpgsign signs by default | PG p. 239 | "run git config --local commit.gpgsign true to automatically have all of their commits in the repository signed by default" |
| Everyone on the team must understand signing | PG p. 239 | "you'll have to make sure that everyone on your team understands how to do so" |
| Skipping that costs rewriting time | PG p. 239 | "you'll end up spending a lot of time helping people figure out how to rewrite their commits with signed versions" |
| Adoption deserves understanding first | PG p. 239 | "Make sure you understand GPG and the benefits of signing things before adopting this as part of your standard workflow" |
