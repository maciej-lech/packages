export builder_image := env("BUILDER_IMAGE", "localhost/packages-builder:latest")
fedora_image := env("FEDORA_IMAGE", "registry.fedoraproject.org/fedora:45@sha256:eb6cfbd441875644bd3f8df8e43347a667753268b42e856441b271c4c2748e43")
copr_owner := "maciej-lech"
clone_url := "https://github.com/maciej-lech/packages.git"

[private]
default:
    @just --list

# Build the builder image (Fedora with mock, rpkg, rpmlint)
builder:
    sudo podman build -t "$builder_image" builder

# Build SPEC in mock the way COPR does; results in mock/ (e.g. just build atomicos/niri/niri.spec -r fedora-45-x86_64)
build $spec *MOCK_ARGS: builder
    #!/usr/bin/env bash
    set -euo pipefail
    CONTAINERS_DIR="${CONTAINERS_DIR:-/var/lib/containers}"
    MOCK_DIR="${MOCK_DIRECTORY:-./mock}"
    SOURCES_DIR="${SOURCES_DIR:-.}"
    mkdir -p "$MOCK_DIR"
    rm -f "$SOURCES_DIR/arch_skipped"
    # mock refuses to run as root; run as the calling user in the mock group (fixed gid 135 in Fedora)
    sudo podman run --privileged --rm -i --pull never \
        -v "$CONTAINERS_DIR:/var/lib/containers:z" \
        -v "$MOCK_DIR:/var/lib/mock:Z" \
        -v "$SOURCES_DIR:/tmp/sources:Z" \
        -w /tmp/sources \
        --user "$(id -u):$(id -g)" \
        --group-entry "mock:x:135:$(id -nu)" \
        -e PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
        -e HOME=/tmp \
        -e MOCK_COPRS="${MOCK_COPRS:-}" \
        "$builder_image" \
        "$spec" {{ MOCK_ARGS }}

# Register PKG (<project>/<name>) in COPR as an rpkg SCM package rebuilt by the webhook on pushes to master; needs ~/.config/copr
copr-add pkg:
    #!/usr/bin/env bash
    set -euo pipefail
    pkg={{ pkg }}
    pkg=${pkg%/}
    name=${pkg##*/}
    args=(--name "$name" --clone-url "{{ clone_url }}" --commit master --subdir "$pkg" --spec "$name.spec"
        --method rpkg --webhook-rebuild on "{{ copr_owner }}/${pkg%%/*}")
    podman run --rm --security-opt label=disable -v "$HOME/.config/copr:/root/.config/copr:ro" \
        "{{ fedora_image }}" bash -c 'dnf -y -q install copr-cli &&
            { copr-cli edit-package-scm "$@" 2>/dev/null || copr-cli add-package-scm "$@"; }' _ "${args[@]}"

# Remove mock results
clean:
    sudo rm -rf mock
