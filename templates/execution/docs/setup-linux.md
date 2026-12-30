# Setting up the computer

Once per computer: the `builder` user. Once per project: the key and the clone.
`<repo>` is the repository's name, `<owner>` the GitHub account.

## The `builder` user (required)

The team runs under a Linux user of its own, without `sudo` and without a `gh`
login, with your home directory closed to it. As yourself:

```bash
sudo adduser builder          # do not add it to sudo or wheel
chmod 700 "$HOME"
```

Then, as `builder` (`sudo -iu builder`):

```bash
git config --global user.name "<name for the commits>"
git config --global user.email "<email for the commits>"
```

Install Claude Code for this user, log in with a separate login, and give it
access to the project's SDK (`environment/requirements.md`).

## The deploy key and the clone

As `builder`:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/deploy_<repo>     # set a passphrase
cat ~/.ssh/deploy_<repo>.pub
```

On GitHub: the repository → Settings → Deploy keys → Add deploy key, paste the
public key and tick **Allow write access**. One key per project.

```bash
GIT_SSH_COMMAND="ssh -i ~/.ssh/deploy_<repo> -o IdentitiesOnly=yes" \
  git clone git@github.com:<owner>/<repo>.git
cd <repo>
scripts/start.sh
```

## What stays open

- The session can use this project's key, forced pushes and pushes to `main`
  included: GitHub does not protect `main` here.
- It can read everything `builder` can, other projects' code included, and has
  full network.
- Another project's key is protected by its passphrase only while it is not
  loaded in an `ssh-agent` of this user. Work on one project at a time.
- The hooks protect against mistakes, not against circumvention.
