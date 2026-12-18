<template>
    <Teleport to="body">
        <div
            v-if="isOpen"
            class="modal-overlay"
            @click.self="!loading && $emit('close')"
        >
            <div
                class="modal-card"
                role="dialog"
                aria-modal="true"
                :aria-labelledby="'listing-modal-title'"
            >
                <div
                    class="modal-icon"
                    :class="`modal-icon--${type}`"
                >
                    <svg
                        v-if="type === 'confirmation'"
                        width="28"
                        height="28"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                    >
                        <circle cx="12" cy="12" r="10" />
                        <path d="M12 8v4" />
                        <path d="M12 16h.01" />
                    </svg>

                    <svg
                        v-else
                        width="28"
                        height="28"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                    >
                        <path d="M20 6 9 17l-5-5" />
                    </svg>
                </div>

                <h2 id="listing-modal-title" class="modal-title">
                    {{ title }}
                </h2>

                <p class="modal-message">
                    {{ message }}
                </p>

                <div class="modal-actions">
                    <button
                        v-if="cancelText"
                        type="button"
                        class="modal-btn modal-btn--cancel"
                        :disabled="loading"
                        @click="$emit('close')"
                    >
                        {{ cancelText }}
                    </button>

                    <button
                        type="button"
                        class="modal-btn modal-btn--confirm"
                        :disabled="loading"
                        @click="$emit('confirm')"
                    >
                        {{ loading ? 'Please wait...' : confirmText }}
                    </button>
                </div>
            </div>
        </div>
    </Teleport>
</template>

<script>
export default {
    name: 'ListingModal',

    props: {
        isOpen: {
            type: Boolean,
            default: false
        },
        type: {
            type: String,
            default: 'confirmation',
            validator: value => ['confirmation', 'success'].includes(value)
        },
        title: {
            type: String,
            required: true
        },
        message: {
            type: String,
            required: true
        },
        confirmText: {
            type: String,
            default: 'Confirm'
        },
        cancelText: {
            type: String,
            default: 'Cancel'
        },
        loading: {
            type: Boolean,
            default: false
        }
    },

    emits: ['close', 'confirm']
}
</script>

<style scoped>
.modal-overlay {
    position: fixed;
    inset: 0;
    z-index: 9999;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    background: rgba(0, 25, 28, 0.55);
    backdrop-filter: blur(3px);
}

.modal-card {
    width: 100%;
    max-width: 440px;
    padding: 32px;
    border-radius: 8px;
    background: #fff;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
    text-align: center;
    animation: modal-enter 0.2s ease-out;
}

.modal-icon {
    width: 56px;
    height: 56px;
    margin: 0 auto 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
}

.modal-icon--confirmation {
    color: #a56b00;
    background: #fff4d6;
}

.modal-icon--success {
    color: #16834a;
    background: #e4f6eb;
}

.modal-title {
    margin: 0 0 12px;
    color: #002f34;
    font-size: 22px;
    font-weight: 700;
}

.modal-message {
    margin: 0;
    color: #587477;
    font-size: 15px;
    line-height: 1.6;
}

.modal-actions {
    display: flex;
    justify-content: center;
    gap: 12px;
    margin-top: 28px;
}

.modal-btn {
    min-width: 120px;
    padding: 12px 20px;
    border: 2px solid #002f34;
    border-radius: 4px;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    transition: 0.15s ease;
}

.modal-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.modal-btn--cancel {
    color: #002f34;
    background: #fff;
}

.modal-btn--cancel:hover:not(:disabled) {
    background: #f2f4f5;
}

.modal-btn--confirm {
    color: #fff;
    background: #002f34;
}

.modal-btn--confirm:hover:not(:disabled) {
    color: #002f34;
    background: #fff;
}

@keyframes modal-enter {
    from {
        opacity: 0;
        transform: translateY(10px) scale(0.98);
    }

    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

@media (max-width: 480px) {
    .modal-card {
        padding: 26px 20px;
    }

    .modal-actions {
        flex-direction: column-reverse;
    }

    .modal-btn {
        width: 100%;
    }
}
</style>