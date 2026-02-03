// Dashboard functionality for MediTrack
class Dashboard {
    constructor() {
        this.init();
    }

    init() {
        this.setupMedicationActions();
        this.setupPeriodicUpdates();
        this.highlightUpcomingMedications();
    }

    setupMedicationActions() {
        // Add confirmation for medication actions
        const takeButtons = document.querySelectorAll('a[href*="take_medication"]');
        const skipButtons = document.querySelectorAll('a[href*="skip_medication"]');

        takeButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                this.confirmMedicationAction(button.href, 'take', 'Are you sure you want to mark this medication as taken?');
            });
        });

        skipButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                this.confirmMedicationAction(button.href, 'skip', 'Are you sure you want to skip this medication?');
            });
        });
    }

    confirmMedicationAction(url, action, message) {
        const modal = this.createConfirmationModal(message, action);
        document.body.appendChild(modal);
        
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();

        modal.querySelector('.btn-confirm').addEventListener('click', () => {
            window.location.href = url;
        });

        modal.addEventListener('hidden.bs.modal', () => {
            modal.remove();
        });
    }

    createConfirmationModal(message, action) {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-${action === 'take' ? 'check' : 'times'} me-2"></i>
                            Confirm Action
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <p>${message}</p>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                        <button type="button" class="btn btn-${action === 'take' ? 'success' : 'warning'} btn-confirm">
                            <i class="fas fa-${action === 'take' ? 'check' : 'times'} me-1"></i>
                            ${action === 'take' ? 'Mark as Taken' : 'Skip Medication'}
                        </button>
                    </div>
                </div>
            </div>
        `;
        return modal;
    }

    setupPeriodicUpdates() {
        // Update the dashboard every 5 minutes to reflect any changes
        setInterval(() => {
            this.updateTimeStatus();
        }, 300000); // 5 minutes

        // Update time status every minute for more accurate "upcoming" indicators
        setInterval(() => {
            this.updateTimeStatus();
        }, 60000); // 1 minute
    }

    updateTimeStatus() {
        const now = new Date();
        const medicationCards = document.querySelectorAll('.medication-card');

        medicationCards.forEach(card => {
            const timeElement = card.querySelector('.time-badge');
            if (timeElement) {
                const timeText = timeElement.textContent.trim();
                const [hours, minutes] = timeText.split(':').map(Number);
                
                const medicationTime = new Date();
                medicationTime.setHours(hours, minutes, 0, 0);

                // Update card styling based on current time
                card.classList.remove('border-secondary', 'border-warning', 'border-light');
                timeElement.classList.remove('bg-secondary', 'bg-warning', 'bg-light', 'text-dark');

                if (medicationTime < now) {
                    // Past due
                    card.classList.add('border-secondary');
                    timeElement.classList.add('bg-secondary');
                } else if (medicationTime <= new Date(now.getTime() + 2 * 60 * 60 * 1000)) {
                    // Upcoming (within 2 hours)
                    card.classList.add('border-warning');
                    timeElement.classList.add('bg-warning', 'text-dark');
                } else {
                    // Future
                    card.classList.add('border-light');
                    timeElement.classList.add('bg-light', 'text-dark');
                }
            }
        });
    }

    highlightUpcomingMedications() {
        const now = new Date();
        const upcomingThreshold = 30 * 60 * 1000; // 30 minutes in milliseconds

        document.querySelectorAll('.medication-card').forEach(card => {
            const timeElement = card.querySelector('.time-badge');
            if (timeElement) {
                const timeText = timeElement.textContent.trim();
                const [hours, minutes] = timeText.split(':').map(Number);
                
                const medicationTime = new Date();
                medicationTime.setHours(hours, minutes, 0, 0);

                const timeDiff = medicationTime.getTime() - now.getTime();

                if (timeDiff > 0 && timeDiff <= upcomingThreshold) {
                    // Add pulse animation for medications due within 30 minutes
                    card.style.animation = 'pulse 2s infinite';
                    
                    // Show notification if not already shown
                    if (!card.dataset.notificationShown) {
                        this.showUpcomingMedicationNotification(card);
                        card.dataset.notificationShown = 'true';
                    }
                }
            }
        });
    }

    showUpcomingMedicationNotification(card) {
        const medicationName = card.querySelector('.card-title').textContent;
        const time = card.querySelector('.time-badge').textContent;
        
        if (window.showToast) {
            showToast(`Upcoming: ${medicationName} at ${time}`, 'warning');
        }
    }
}

// Add CSS for pulse animation
const style = document.createElement('style');
style.textContent = `
    @keyframes pulse {
        0% {
            box-shadow: 0 0 0 0 rgba(var(--bs-warning-rgb), 0.7);
        }
        70% {
            box-shadow: 0 0 0 10px rgba(var(--bs-warning-rgb), 0);
        }
        100% {
            box-shadow: 0 0 0 0 rgba(var(--bs-warning-rgb), 0);
        }
    }
`;
document.head.appendChild(style);

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new Dashboard();
});
