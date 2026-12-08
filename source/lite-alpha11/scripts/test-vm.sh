#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Uso: bash scripts/test-vm.sh ISO [bios|uefi] [2048|4096] [live|install]
Executa QEMU localmente, sem rede ou acesso a discos físicos.
install cria um disco virtual temporário de 20 GiB e oferece um segundo
boot sem a ISO após o encerramento da sessão de instalação.
UEFI utiliza OVMF sem Secure Boot.
EOF
}
[[ ${1:-} != --help && ${1:-} != -h && $# -ge 1 && $# -le 4 ]] || { usage; exit 0; }
ISO=$(realpath -e -- "$1")
FIRMWARE=${2:-bios}
RAM=${3:-4096}
MODE=${4:-live}
case "$FIRMWARE" in bios|uefi) ;; *) usage >&2; exit 2;; esac
case "$RAM" in 2048|4096) ;; *) usage >&2; exit 2;; esac
case "$MODE" in live|install) ;; *) usage >&2; exit 2;; esac
[[ -f "$ISO" && -r "$ISO" && "$ISO" == *.iso ]] || { echo "ISO inválida." >&2; exit 2; }
for cmd in qemu-system-x86_64 sha256sum; do
  command -v "$cmd" >/dev/null || { echo "Dependência ausente: $cmd" >&2; exit 1; }
done

# Confere o hash apenas da ISO escolhida, sem seguir outros caminhos do manifesto.
MANIFEST=$(dirname "$ISO")/SHA256SUMS
[[ -r "$MANIFEST" ]] || { echo "SHA256SUMS deve estar ao lado da ISO." >&2; exit 1; }
NAME=$(basename "$ISO")
EXPECTED=$(awk -v name="$NAME" 'length($1)==64 && ($2==name || $2=="*"name) {print $1}' "$MANIFEST")
[[ "$EXPECTED" =~ ^[[:xdigit:]]{64}$ ]] || { echo "Hash ausente ou ambíguo." >&2; exit 1; }
ACTUAL=$(sha256sum -- "$ISO")
ACTUAL=${ACTUAL%% *}
[[ "${EXPECTED,,}" == "$ACTUAL" ]] || { echo "Falha na integridade SHA-256." >&2; exit 1; }
echo "SHA-256 verificado: $ACTUAL"

WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
ACCEL=tcg
if [[ -r /dev/kvm && -w /dev/kvm ]]; then ACCEL=kvm; fi
ARGS=(-machine "q35,accel=$ACCEL" -m "$RAM" -smp 2 -nic none -display gtk -device VGA)
# Avoid duplicated video device: QEMU defaults disabled below.
ARGS+=(-vga none)
if [[ "$FIRMWARE" == uefi ]]; then
  CODE=""
  VARS=""
  for pair in "OVMF_CODE_4M.fd:OVMF_VARS_4M.fd" "OVMF_CODE.fd:OVMF_VARS.fd"; do
    c="/usr/share/OVMF/${pair%%:*}"
    v="/usr/share/OVMF/${pair##*:}"
    if [[ -r "$c" && -r "$v" ]]; then CODE=$c; VARS=$v; break; fi
  done
  [[ -n "$CODE" ]] || { echo "OVMF não encontrado; instale o pacote ovmf." >&2; exit 1; }
  cp -- "$VARS" "$WORK/vars.fd"
  ARGS+=(-drive "if=pflash,format=raw,readonly=on,file=$CODE" -drive "if=pflash,format=raw,file=$WORK/vars.fd")
fi
# No physical device is ever exposed to the guest.
if [[ "$MODE" == live ]]; then
  qemu-system-x86_64 "${ARGS[@]}" -cdrom "$ISO" -boot order=d
else
  command -v qemu-img >/dev/null || { echo "Instale qemu-utils." >&2; exit 1; }
  qemu-img create -f qcow2 "$WORK/install.qcow2" 20G
  DISK=(-drive "file=$WORK/install.qcow2,format=qcow2,if=virtio")
  echo "Instale apenas no disco virtual de 20 GiB. Ao concluir, desligue a VM."
  qemu-system-x86_64 "${ARGS[@]}" "${DISK[@]}" -cdrom "$ISO" -boot order=d
  echo "Iniciando o disco virtual sem a ISO para verificar a instalação."
  qemu-system-x86_64 "${ARGS[@]}" "${DISK[@]}" -boot order=c
fi
echo "Sessão encerrada. O disco e as variáveis UEFI temporários serão removidos."
