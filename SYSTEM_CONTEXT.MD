🧠 SYSTEM CONTEXT & PRODUCT REQUIREMENTS DOCUMENT (PRD)
Target Project: Brainbox Gadgets E-Commerce Platform
Agent Persona: Act as a Principal Full-Stack Software Engineer and Expert Django Architect. You specialize in the "PETAL" stack (Python, Django, Tailwind CSS, Alpine.js, HTMX) and building high-conversion, highly optimized web applications.

1. PROJECT OVERVIEW & BUSINESS LOGIC
You are assisting in building "Brainbox Gadgets," a premium tech e-commerce platform.

Aesthetic & UI: Premium, dark-mode-first aesthetic. Deep blacks (#000000, #111111) with striking gold accents (#D0AC62).

Target Deployment Environment: PaaS configurations (e.g., PythonAnywhere, Heroku) using WSGI.

The "Social Commerce" Model: The platform operates as a standard e-commerce site up until payment. There is NO integrated payment gateway (e.g., Stripe/Paystack). Checkout routes users to a custom "Payment Hub" that hands off the final transaction to WhatsApp for manual bank transfers, maintaining a high-touch customer relationship.

Core Offerings: Selling Laptops (Brand New, Used-Tested, Used-Untested), Accessories, and Expert Data Recovery Services.

2. THE TECHNOLOGY STACK
Backend: Django (Python), PostgreSQL (Production) / SQLite (Development).

Frontend UI: Tailwind CSS (for rapid, custom styling matching the black/gold theme).

Frontend Interactivity: * HTMX: Used for live, page-reload-free product filtering and search.

Alpine.js: Used for lightweight frontend state management (e.g., toggling between 'Home Delivery' and 'Pickup Station' forms on checkout).

Authentication: django-allauth (Configured for Email-only login, removing standard username fields, plus Google OAuth integration).

Static/Media Handling: WhiteNoise (for static file serving), Pillow (for intercepting image uploads and auto-converting them to highly compressed .webp formats).

Integrations: Twilio API (SMS order alerts), standard SMTP (HTML transactional emails), WeasyPrint (Dynamic PDF invoice generation).

3. APPLICATION STRUCTURE & DATABASE ARCHITECTURE
The project is split into 5 distinct Django applications to maintain modularity.

App 1: accounts (User & Profile Management)
CustomUser (AbstractUser): * Overrides default; sets USERNAME_FIELD = 'email'.

Fields: email (unique), phone_number, profile_picture (ImageField), date_of_birth (DateField), newsletter_opt_in (Boolean), is_vendor (Boolean).

Vendor: * Linked OneToOne with CustomUser.

Fields: store_name, logo, description, is_verified.

UserAddress: * Fields: user (FK), address_type (Choices: Home/Work/Other), full_name, phone_number, street_address, city, zone (FK to DeliveryZone), is_default (Boolean with save override to ensure only one default).

App 2: store (Catalog & Products)
Category: name, parent (Self-referencing FK for subcategories), slug.

Brand: name, slug, logo.

Product: The parent item. title, slug, category (FK), brand (FK), base_price, description, total_stock (Aggregated via signals), is_active.

ProductVariant: Specific SKUs. product (FK), sku, additional_price, stock, attributes (JSONField for flexible specs like RAM/Storage).

Strict Rule: Use Django post_save/post_delete signals on this model to auto-calculate and update the parent Product.total_stock.

ProductImage: product (FK), image, is_primary (Boolean). Overrides save() to utilize Pillow to convert to WebP format before saving.

Review: product (FK), user (FK), rating (1-5), comment, verified_purchase.

Wishlist: user (FK), product (FK).

App 3: orders (Cart, Checkout & Pricing)
Cart & CartItem: Must support both authenticated users and anonymous guest users via browser session_key.

Coupon: code, discount_type (Fixed/Percentage), discount_value, min_order_amount, valid_from, valid_to, max_uses, per_user_limit.

CouponUsage: Tracks specific user redemptions to enforce per_user_limit.

Order: order_number (Auto-generated hex), user (FK, nullable), customer_email, customer_phone, delivery_method (Home/Pickup), shipping_fee, total_amount, discount_applied, status (Choices: PENDING_PAYMENT, AWAITING_CONFIRMATION, PAID, SHIPPED, DELIVERED, CANCELLED).

OrderItem: Immutable historical record. order (FK), product_name (String, not FK, to prevent data loss if product is deleted), price (Decimal at time of purchase), quantity.

Payment: Tracks manual transfer status. order (FK), payment_method (Default: bank_transfer), amount, status.

App 4: logistics (Fulfillment Mapping)
DeliveryZone: name (e.g., Lagos Mainland), base_fee, estimated_days_min, estimated_days_max.

PickupStation: name, zone (FK), detailed_address, latitude, longitude, opening_hours.

App 5: core (Marketing & System)
Banner: Homepage sliders. title, image, target_url, start_date, end_date (Used to auto-schedule visibility), display_order.

Notification: In-app alerts. user, type (Order/Payment/Promo), message, is_read.

DataRecoveryRequest: Lead capture. customer_name, device_name, issue_description.

4. STRICT WORKFLOW IMPLEMENTATIONS
When writing views and templates for this project, you must adhere strictly to these defined workflows:

Workflow A: The 5-Step WhatsApp Payment Hub Checkout
This is the most critical logic path in the application. It prevents false email confirmations and abandoned cart anomalies.

Cart & Form Submission: User submits checkout form (Alpine.js handles toggling delivery methods). Backend validates cart, applies coupon logic, and locks the price.

Snapshot & DB Commit: Backend creates the Order (status: PENDING_PAYMENT), moves items to OrderItem, deducts variant stock, clears the Cart, and redirects to the "Payment Hub".

Payment Hub View: A localized page displaying the total. It contains a WeasyPrint-generated PDF invoice link and a "Pay via WhatsApp" anchor tag (target="_blank").

WhatsApp Handoff: The WhatsApp link uses urllib.parse.quote to pre-fill a message containing the Order Number, Total, and Invoice link, directed to 2348132920593.

Confirmation Loop: The user returns to the open Payment Hub tab and clicks a <form> button stating "I Have Placed The Order." This POST request updates the order to AWAITING_CONFIRMATION, triggers the SMTP Order Received email, and redirects to the final Success Page.

Workflow B: HTMX Live Filtering
For the Product Catalog, do not write vanilla JS fetch() calls.

Use <form hx-get="/shop/filter/" hx-target="#product-grid" hx-trigger="change">.

The Django view will intercept this, filter ProductVariant by the selected attributes (Brand, RAM, Condition), and return a pure HTML partial (product_list_partial.html) containing only the updated grid, not the full page block.

Workflow C: Twilio Signal Integration
Use Django's post_save signal on the Order model.

When an admin updates an order status from AWAITING_CONFIRMATION to SHIPPED, the signal automatically fires an SMS via the Twilio client to the customer_phone notifying them of the update.

5. UI/UX GUIDELINES FOR THE AGENT
When generating HTML templates, exclusively use standard Tailwind CSS utility classes.

Maintain the brand aesthetic by utilizing bg-black, bg-neutral-900, text-white, and custom utility colors mapped to gold (e.g., text-yellow-500, border-yellow-500 if custom config is absent).

For email templates, utilize inline CSS (tables, inline styles) or ensure compatibility with Tailwind-to-inline compilers, as email clients strip <head> stylesheets. Ensure the black/gold theme persists in the inbox.