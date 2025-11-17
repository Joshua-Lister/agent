/**
 * Adaptive Feedback Widget
 * Embeddable customer feedback widget for websites
 *
 * Usage:
 * <script src="feedback-widget.js"></script>
 * <script>
 *   FeedbackWidget.init({
 *     apiKey: 'your-api-key',
 *     apiUrl: 'http://localhost:8000',
 *     position: 'bottom-right',
 *     theme: 'light'
 *   });
 * </script>
 */

(function(window) {
    'use strict';

    const FeedbackWidget = {
        config: {
            apiKey: '',
            apiUrl: 'http://localhost:8000',
            position: 'bottom-right',
            theme: 'light',
            buttonText: '💬 Feedback',
            categories: [
                { value: 'suggestion', label: 'Suggestion' },
                { value: 'improvement', label: 'Improvement' },
                { value: 'complaint', label: 'Complaint' },
                { value: 'bug_report', label: 'Bug Report' },
                { value: 'feature_request', label: 'Feature Request' },
                { value: 'product_quality', label: 'Product Quality' },
                { value: 'service_quality', label: 'Service Quality' },
                { value: 'other', label: 'Other' }
            ]
        },

        isOpen: false,
        widgetElement: null,
        buttonElement: null,

        init: function(options) {
            // Merge options with default config
            Object.assign(this.config, options);

            if (!this.config.apiKey) {
                console.error('FeedbackWidget: API key is required');
                return;
            }

            // Wait for DOM to be ready
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', () => this.render());
            } else {
                this.render();
            }
        },

        render: function() {
            // Create button
            this.createButton();

            // Create widget form
            this.createWidget();

            // Inject styles
            this.injectStyles();
        },

        createButton: function() {
            this.buttonElement = document.createElement('button');
            this.buttonElement.id = 'feedback-widget-button';
            this.buttonElement.className = `feedback-widget-button ${this.config.position} ${this.config.theme}`;
            this.buttonElement.innerHTML = this.config.buttonText;
            this.buttonElement.onclick = () => this.toggleWidget();

            document.body.appendChild(this.buttonElement);
        },

        createWidget: function() {
            this.widgetElement = document.createElement('div');
            this.widgetElement.id = 'feedback-widget';
            this.widgetElement.className = `feedback-widget ${this.config.position} ${this.config.theme}`;
            this.widgetElement.style.display = 'none';

            this.widgetElement.innerHTML = `
                <div class="feedback-widget-header">
                    <h3>Share Your Feedback</h3>
                    <button class="feedback-widget-close" onclick="FeedbackWidget.closeWidget()">&times;</button>
                </div>
                <div class="feedback-widget-body">
                    <form id="feedback-form">
                        <div class="form-group">
                            <label for="feedback-category">Type</label>
                            <select id="feedback-category" required>
                                <option value="">Select a type...</option>
                                ${this.config.categories.map(cat =>
                                    `<option value="${cat.value}">${cat.label}</option>`
                                ).join('')}
                            </select>
                        </div>

                        <div class="form-group">
                            <label for="feedback-title">Title</label>
                            <input
                                type="text"
                                id="feedback-title"
                                placeholder="Brief summary"
                                required
                                minlength="5"
                                maxlength="200"
                            />
                        </div>

                        <div class="form-group">
                            <label for="feedback-description">Details</label>
                            <textarea
                                id="feedback-description"
                                placeholder="Please provide details..."
                                required
                                minlength="10"
                                rows="5"
                            ></textarea>
                        </div>

                        <div class="form-group">
                            <label for="feedback-name">Name (Optional)</label>
                            <input
                                type="text"
                                id="feedback-name"
                                placeholder="Your name"
                            />
                        </div>

                        <div class="form-group">
                            <label for="feedback-email">Email (Optional)</label>
                            <input
                                type="email"
                                id="feedback-email"
                                placeholder="your@email.com"
                            />
                        </div>

                        <div id="feedback-message" class="feedback-message"></div>

                        <div class="form-actions">
                            <button type="button" class="btn-secondary" onclick="FeedbackWidget.closeWidget()">
                                Cancel
                            </button>
                            <button type="submit" class="btn-primary">
                                Submit Feedback
                            </button>
                        </div>
                    </form>
                </div>
            `;

            document.body.appendChild(this.widgetElement);

            // Add form submit handler
            const form = document.getElementById('feedback-form');
            form.onsubmit = (e) => this.submitFeedback(e);
        },

        toggleWidget: function() {
            if (this.isOpen) {
                this.closeWidget();
            } else {
                this.openWidget();
            }
        },

        openWidget: function() {
            this.widgetElement.style.display = 'block';
            this.buttonElement.style.display = 'none';
            this.isOpen = true;

            // Clear any previous messages
            document.getElementById('feedback-message').innerHTML = '';
        },

        closeWidget: function() {
            this.widgetElement.style.display = 'none';
            this.buttonElement.style.display = 'flex';
            this.isOpen = false;

            // Reset form
            document.getElementById('feedback-form').reset();
        },

        submitFeedback: async function(event) {
            event.preventDefault();

            const form = event.target;
            const submitButton = form.querySelector('button[type="submit"]');
            const messageEl = document.getElementById('feedback-message');

            // Disable submit button
            submitButton.disabled = true;
            submitButton.textContent = 'Submitting...';
            messageEl.innerHTML = '';

            // Gather form data
            const feedbackData = {
                category: document.getElementById('feedback-category').value,
                title: document.getElementById('feedback-title').value,
                description: document.getElementById('feedback-description').value,
                customer_name: document.getElementById('feedback-name').value || null,
                customer_email: document.getElementById('feedback-email').value || null,
                page_url: window.location.href,
                metadata: {
                    user_agent: navigator.userAgent,
                    screen_resolution: `${window.screen.width}x${window.screen.height}`,
                    timestamp: new Date().toISOString()
                }
            };

            try {
                const response = await fetch(`${this.config.apiUrl}/api/feedback/submit`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-API-Key': this.config.apiKey
                    },
                    body: JSON.stringify(feedbackData)
                });

                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Failed to submit feedback');
                }

                const result = await response.json();

                // Show success message
                messageEl.innerHTML = `
                    <div class="success-message">
                        ✓ Thank you for your feedback! We've received it and will review it shortly.
                    </div>
                `;

                // Reset form
                form.reset();

                // Close widget after 2 seconds
                setTimeout(() => {
                    this.closeWidget();
                }, 2000);

            } catch (error) {
                console.error('Error submitting feedback:', error);
                messageEl.innerHTML = `
                    <div class="error-message">
                        ✗ Failed to submit feedback: ${error.message}
                    </div>
                `;
            } finally {
                // Re-enable submit button
                submitButton.disabled = false;
                submitButton.textContent = 'Submit Feedback';
            }
        },

        injectStyles: function() {
            if (document.getElementById('feedback-widget-styles')) {
                return; // Styles already injected
            }

            const styles = document.createElement('style');
            styles.id = 'feedback-widget-styles';
            styles.textContent = `
                /* Feedback Widget Styles */
                .feedback-widget-button {
                    position: fixed;
                    z-index: 9998;
                    padding: 12px 24px;
                    border: none;
                    border-radius: 24px;
                    font-size: 16px;
                    font-weight: 600;
                    cursor: pointer;
                    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
                    transition: all 0.3s ease;
                    display: flex;
                    align-items: center;
                    gap: 8px;
                }

                .feedback-widget-button.bottom-right {
                    bottom: 24px;
                    right: 24px;
                }

                .feedback-widget-button.bottom-left {
                    bottom: 24px;
                    left: 24px;
                }

                .feedback-widget-button.light {
                    background: #4F46E5;
                    color: white;
                }

                .feedback-widget-button.dark {
                    background: #1F2937;
                    color: white;
                }

                .feedback-widget-button:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
                }

                .feedback-widget {
                    position: fixed;
                    z-index: 9999;
                    width: 420px;
                    max-width: calc(100vw - 48px);
                    max-height: calc(100vh - 48px);
                    border-radius: 12px;
                    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
                    overflow: hidden;
                }

                .feedback-widget.bottom-right {
                    bottom: 24px;
                    right: 24px;
                }

                .feedback-widget.bottom-left {
                    bottom: 24px;
                    left: 24px;
                }

                .feedback-widget.light {
                    background: white;
                    color: #1F2937;
                }

                .feedback-widget.dark {
                    background: #1F2937;
                    color: white;
                }

                .feedback-widget-header {
                    padding: 20px;
                    background: #4F46E5;
                    color: white;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }

                .feedback-widget-header h3 {
                    margin: 0;
                    font-size: 18px;
                    font-weight: 600;
                }

                .feedback-widget-close {
                    background: none;
                    border: none;
                    color: white;
                    font-size: 28px;
                    cursor: pointer;
                    padding: 0;
                    width: 32px;
                    height: 32px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    border-radius: 4px;
                }

                .feedback-widget-close:hover {
                    background: rgba(255, 255, 255, 0.1);
                }

                .feedback-widget-body {
                    padding: 20px;
                    max-height: calc(100vh - 160px);
                    overflow-y: auto;
                }

                .form-group {
                    margin-bottom: 16px;
                }

                .form-group label {
                    display: block;
                    margin-bottom: 6px;
                    font-weight: 500;
                    font-size: 14px;
                }

                .form-group input,
                .form-group textarea,
                .form-group select {
                    width: 100%;
                    padding: 10px 12px;
                    border: 1px solid #D1D5DB;
                    border-radius: 6px;
                    font-size: 14px;
                    font-family: inherit;
                    box-sizing: border-box;
                }

                .form-group input:focus,
                .form-group textarea:focus,
                .form-group select:focus {
                    outline: none;
                    border-color: #4F46E5;
                    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
                }

                .form-actions {
                    display: flex;
                    gap: 12px;
                    margin-top: 20px;
                }

                .btn-primary,
                .btn-secondary {
                    flex: 1;
                    padding: 10px 20px;
                    border: none;
                    border-radius: 6px;
                    font-size: 14px;
                    font-weight: 600;
                    cursor: pointer;
                    transition: all 0.2s;
                }

                .btn-primary {
                    background: #4F46E5;
                    color: white;
                }

                .btn-primary:hover:not(:disabled) {
                    background: #4338CA;
                }

                .btn-primary:disabled {
                    opacity: 0.6;
                    cursor: not-allowed;
                }

                .btn-secondary {
                    background: #F3F4F6;
                    color: #374151;
                }

                .btn-secondary:hover {
                    background: #E5E7EB;
                }

                .feedback-message {
                    margin: 16px 0;
                }

                .success-message {
                    padding: 12px;
                    background: #D1FAE5;
                    color: #065F46;
                    border-radius: 6px;
                    font-size: 14px;
                }

                .error-message {
                    padding: 12px;
                    background: #FEE2E2;
                    color: #991B1B;
                    border-radius: 6px;
                    font-size: 14px;
                }

                @media (max-width: 480px) {
                    .feedback-widget {
                        width: 100%;
                        max-width: 100vw;
                        max-height: 100vh;
                        bottom: 0 !important;
                        left: 0 !important;
                        right: 0 !important;
                        border-radius: 0;
                    }

                    .feedback-widget-button {
                        bottom: 16px !important;
                        right: 16px !important;
                    }
                }
            `;

            document.head.appendChild(styles);
        }
    };

    // Expose to global scope
    window.FeedbackWidget = FeedbackWidget;

})(window);
