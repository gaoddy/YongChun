#!/bin/sh
# 唯一允许的 worktree 创建入口。规则见 runbooks/implementation/worktree.md。
#
# 用法：worktree_create.sh <branch> [base] [--root DIR]
#   branch  任务分支名，需带白名单前缀，见下方 branch_prefixes
#   base    基线分支，缺省为队列配置的 project.base_branch，再缺省为 develop
#   --root  worktree 根目录，缺省为 <repo>/.worktrees
#
# 成功时把新建 worktree 的绝对路径打印到 stdout；失败时退出码非 0，原因写到 stderr。

set -eu

# 分支前缀白名单，与 worktree_cleanup.py 的 prefixes 保持一致。
branch_prefixes="feature/ fix/ hotfix/ chore/ docs/ refactor/ test/ perf/ ci/ build/ release/"

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
log_repo=""
start_ns=""
if command -v python3 >/dev/null 2>&1; then
    start_ns=$(python3 -c 'import time; print(time.time_ns())' 2>/dev/null || true)
fi

# 尽力而为：日志写入失败不影响创建结果与输出。
log_event() {
    [ -n "$log_repo" ] || return 0
    command -v python3 >/dev/null 2>&1 || return 0
    log_outcome=$1
    log_message=${2:-}
    end_ns=$(python3 -c 'import time; print(time.time_ns())' 2>/dev/null || true)
    log_duration_ms=""
    if [ -n "$start_ns" ] && [ -n "$end_ns" ]; then
        log_duration_ms=$(( (end_ns - start_ns) / 1000000 ))
    fi
    set -- --repo "$log_repo" --event create \
        --field "branch=${branch:-}" --field "base=${base:-}" \
        --field "target=${target:-}" --field "outcome=$log_outcome"
    if [ -n "$log_duration_ms" ]; then
        set -- "$@" --field "duration_ms=$log_duration_ms"
    fi
    if [ -n "$log_message" ]; then
        set -- "$@" --field "message=$log_message"
    fi
    python3 "$script_dir/worktree_log.py" "$@" >/dev/null 2>&1 || true
}

usage() {
    printf '用法: %s <branch> [base] [--root DIR]\n' "$(basename "$0")" >&2
    exit 2
}

die() {
    log_event error "$1"
    printf '%s\n' "$1" >&2
    exit 1
}

branch=""
base=""
root=""
while [ $# -gt 0 ]; do
    case "$1" in
        --root)
            [ $# -ge 2 ] || usage
            root="$2"
            shift 2
            ;;
        -h|--help)
            usage
            ;;
        -*)
            usage
            ;;
        *)
            if [ -z "$branch" ]; then
                branch="$1"
            elif [ -z "$base" ]; then
                base="$1"
            else
                usage
            fi
            shift
            ;;
    esac
done
[ -n "$branch" ] || usage

# 1) 必须在 git 仓库内执行
repo=$(git rev-parse --show-toplevel 2>/dev/null) || die "不在 git 仓库内执行"
cd "$repo"
common_dir=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)
if [ -n "$common_dir" ]; then
    log_repo=$(dirname "$common_dir")
else
    log_repo=$repo
fi

# 2) 读取队列配置（存在时）
config=""
for candidate in "$repo/.yongchun/worktree-merge-queue.toml" \
                 "$repo/.codex/worktree-merge-queue-delivery.toml"; do
    if [ -f "$candidate" ]; then
        config="$candidate"
        break
    fi
done

read_config() {
    awk -v want_section="$2" -v want_key="$3" '
        /^[[:space:]]*#/ { next }
        /^[[:space:]]*\[/ {
            section = $0
            gsub(/[][[:space:]]/, "", section)
            next
        }
        section == want_section {
            pos = index($0, "=")
            if (pos == 0) next
            key = substr($0, 1, pos - 1)
            value = substr($0, pos + 1)
            gsub(/^[[:space:]]+|[[:space:]]+$/, "", key)
            gsub(/^[[:space:]]+|[[:space:]]+$/, "", value)
            gsub(/^"|"$/, "", value)
            if (key == want_key) {
                print value
                exit
            }
        }
    ' "$1"
}

config_base=""
if [ -n "$config" ]; then
    config_base=$(read_config "$config" project base_branch)
fi

[ -n "$base" ] || base="${config_base:-develop}"

# 3) 基线必须存在
git rev-parse --verify --quiet "$base^{commit}" >/dev/null \
    || die "基线分支不存在: $base"

# 4) 分支名合法，且前缀在白名单内
git check-ref-format --branch "$branch" >/dev/null 2>&1 \
    || die "分支名非法: $branch"

case "$branch" in
    feature/*|fix/*|hotfix/*|chore/*|docs/*|refactor/*|test/*|perf/*|ci/*|build/*|release/*) ;;
    *) die "分支必须带前缀: $branch_prefixes" ;;
esac

# 5) 工作区必须干净，避免把未提交改动带进 worktree 判定
if [ -n "$(git status --porcelain)" ]; then
    die "工作区不干净，先提交或清理改动再创建 worktree"
fi

# 6) 目标路径不能已存在
[ -n "$root" ] || root="$repo/.worktrees"
slug=$(printf '%s' "$branch" | tr '/' '-')
target="$root/$slug"
[ ! -e "$target" ] || die "目标目录已存在: $target"

# 7) worktree 根必须在忽略范围内，避免污染 git status
relative_root=${root#"$repo"/}
if [ "$relative_root" != "$root" ]; then
    git check-ignore --quiet -- "$relative_root/probe" \
        || die "worktree 目录未被忽略，先把 /$relative_root/ 写入 .gitignore"
fi
mkdir -p "$root"

# 8) 创建：已有分支直接挂载，否则从基线新建
if git show-ref --verify --quiet "refs/heads/$branch"; then
    git worktree add "$target" "$branch" >&2
else
    git worktree add -b "$branch" "$target" "$base" >&2
fi

log_event ok
printf '%s\n' "$target"
