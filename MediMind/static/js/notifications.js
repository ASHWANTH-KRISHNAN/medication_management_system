// Notification system for MediTrack
class NotificationManager {
    constructor() {
        this.checkInterval = 60000; // Check every minute
        this.lastNotificationCheck = Date.now();
        this.init();
    }

    init() {
        // Request notification permission
        this.requestPermission();
        
        // Set up notification button
        this.setupNotificationButton();
        
        // Start checking for notifications
        this.startNotificationCheck();
        
        // Check for notifications immediately
        this.checkNotifications();
    }

    async requestPermission() {
        if ('Notification' in window) {
            if (Notification.permission === 'default') {
                await Notification.requestPermission();
            }
        }
    }

    setupNotificationButton() {
        const notificationBtn = document.getElementById('notificationBtn');
        const notificationModal = new bootstrap.Modal(document.getElementById('notificationModal'));
        
        if (notificationBtn) {
            notificationBtn.addEventListener('click', () => {
                this.showNotificationModal();
                notificationModal.show();
            });
        }
    }

    startNotificationCheck() {
        setInterval(() => {
            this.checkNotifications();
        }, this.checkInterval);
    }

    async checkNotifications() {
        try {
            const response = await fetch('/api/notifications');
            const notifications = await response.json();
            
            this.updateNotificationBadge(notifications.length);
            this.processNotifications(notifications);
            
        } catch (error) {
            console.error('Error checking notifications:', error);
        }
    }

    updateNotificationBadge(count) {
        const badge = document.getElementById('notificationBadge');
        if (badge) {
            if (count > 0) {
                badge.textContent = count > 99 ? '99+' : count;
                badge.classList.remove('d-none');
            } else {
                badge.classList.add('d-none');
            }
        }
    }

    processNotifications(notifications) {
        notifications.forEach(notification => {
            if (notification.type === 'medication_reminder') {
                this.showMedicationReminder(notification);
            } else if (notification.type === 'low_stock') {
                this.showLowStockAlert(notification);
            }
        });
    }

    showMedicationReminder(notification) {
        if ('Notification' in window && Notification.permission === 'granted') {
            const browserNotification = new Notification('Medication Reminder', {
                body: notification.message,
                icon: '/static/icons/pill-icon.png',
                tag: `medication-${notification.medication.id}`,
                requireInteraction: true
            });

            browserNotification.onclick = () => {
                window.focus();
                browserNotification.close();
                // Navigate to dashboard
                window.location.href = '/dashboard';
            };

            // Auto close after 10 seconds
            setTimeout(() => {
                browserNotification.close();
            }, 10000);
        }
    }

    showLowStockAlert(notification) {
        if ('Notification' in window && Notification.permission === 'granted') {
            const browserNotification = new Notification('Low Stock Alert', {
                body: notification.message,
                icon: '/static/icons/warning-icon.png',
                tag: `low-stock-${notification.medication.id}`
            });

            browserNotification.onclick = () => {
                window.focus();
                browserNotification.close();
                window.location.href = '/dashboard';
            };
        }
    }

    async showNotificationModal() {
        try {
            const response = await fetch('/api/notifications');
            const notifications = await response.json();
            
            const content = document.getElementById('notificationContent');
            
            if (notifications.length === 0) {
                content.innerHTML = `
                    <div class="text-center text-muted">
                        <i class="fas fa-bell-slash fa-2x mb-2"></i>
                        <p>No notifications</p>
                    </div>
                `;
            } else {
                content.innerHTML = notifications.map(notification => {
                    let icon = 'fas fa-bell';
                    let bgClass = 'bg-light';
                    
                    if (notification.type === 'medication_reminder') {
                        icon = 'fas fa-pills';
                        bgClass = 'bg-info';
                    } else if (notification.type === 'low_stock') {
                        icon = 'fas fa-exclamation-triangle';
                        bgClass = 'bg-warning';
                    }
                    
                    return `
                        <div class="d-flex align-items-start p-3 border-bottom">
                            <div class="flex-shrink-0">
                                <div class="rounded-circle ${bgClass} p-2 text-white">
                                    <i class="${icon}"></i>
                                </div>
                            </div>
                            <div class="flex-grow-1 ms-3">
                                <h6 class="mb-1">${notification.message}</h6>
                                ${notification.patient ? `<small class="text-muted">Patient: ${notification.patient.name}</small>` : ''}
                                ${notification.time ? `<small class="text-muted d-block">Time: ${notification.time}</small>` : ''}
                            </div>
                        </div>
                    `;
                }).join('');
            }
            
        } catch (error) {
            console.error('Error loading notifications:', error);
            document.getElementById('notificationContent').innerHTML = `
                <div class="text-center text-danger">
                    <i class="fas fa-exclamation-circle fa-2x mb-2"></i>
                    <p>Error loading notifications</p>
                </div>
            `;
        }
    }
}

// Initialize notification manager when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new NotificationManager();
});

// Utility function to show toast notifications
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toastContainer') || createToastContainer();
    
    const toastId = 'toast-' + Date.now();
    const toast = document.createElement('div');
    toast.id = toastId;
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove toast element after it's hidden
    toast.addEventListener('hidden.bs.toast', () => {
        toast.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    container.style.zIndex = '1080';
    document.body.appendChild(container);
    return container;
}
