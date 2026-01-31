# DaisySites - Entity Relationship Diagram (ERD)

## Document Overview

This document provides a comprehensive Entity Relationship Diagram (ERD) for the DaisySites e-commerce platform. It illustrates all database tables, their relationships, cardinalities, and key constraints.

**Project:** DaisySites  
**Database:** PostgreSQL  
**Framework:** Django 4.2+  
**Last Updated:** January 2026

---

## Table of Contents

1. [Complete ERD Diagram](#complete-erd-diagram)
2. [Table Relationships Summary](#table-relationships-summary)
3. [Detailed Relationship Descriptions](#detailed-relationship-descriptions)
4. [Visual Relationship Flow](#visual-relationship-flow)
5. [Database Tables Overview](#database-tables-overview)

---

## Complete ERD Diagram

### Mermaid ERD (Interactive)

> **Note:** If the diagram below doesn't render, try copying the code block and pasting it into [Mermaid Live Editor](https://mermaid.live) to test and debug.

```mermaid
erDiagram
    User ||--|| Cart : has
    User ||--o{ Order : places
    User ||--o{ Review : writes
    User ||--o{ BlogPost : authors
    User ||--o{ BlogComment : posts
    User ||--o{ Consultation : books
    
    Category ||--o{ Product : contains
    Product ||--o{ ProductImage : has
    Product ||--o{ Review : receives
    Product ||--o{ CartItem : in
    Product ||--o{ OrderItem : ordered
    
    Cart ||--o{ CartItem : contains
    Order ||--o{ OrderItem : contains
    Order ||--|| Payment : has
    
    BlogCategory ||--o{ BlogPost : categorizes
    BlogPost ||--o{ BlogComment : receives
    ConsultationType ||--o{ Consultation : offers
    
    User {
        int id PK
        varchar username UK
        varchar email UK
        varchar first_name
        varchar last_name
        varchar phone_number
        varchar address
        varchar city
        varchar state
        varchar postal_code
        varchar country
        boolean is_active
        timestamp date_joined
    }
    
    Category {
        int id PK
        varchar name UK
        varchar slug UK
        varchar description
        varchar image
        timestamp created_at
        timestamp updated_at
    }
    
    Product {
        int id PK
        int category_id FK
        varchar name
        varchar slug UK
        varchar description
        decimal price
        decimal discount_price
        int stock
        boolean is_active
        boolean featured
        timestamp created_at
        timestamp updated_at
    }
    
    ProductImage {
        int id PK
        int product_id FK
        varchar image
        boolean is_primary
        timestamp created_at
    }
    
    Review {
        int id PK
        int product_id FK
        int user_id FK
        int rating
        varchar comment
        timestamp created_at
        timestamp updated_at
    }
    
    Testimonial {
        int id PK
        varchar name
        varchar designation
        varchar content
        int rating
        varchar avatar_color
        boolean is_active
        int display_order
        timestamp created_at
        timestamp updated_at
    }
    
    Cart {
        int id PK
        int user_id FK
        timestamp created_at
        timestamp updated_at
    }
    
    CartItem {
        int id PK
        int cart_id FK
        int product_id FK
        int quantity
        timestamp created_at
        timestamp updated_at
    }
    
    Order {
        int id PK
        varchar order_number UK
        int user_id FK
        varchar full_name
        varchar email
        varchar phone
        varchar address
        varchar city
        varchar state
        varchar postal_code
        varchar country
        varchar status
        decimal total_amount
        varchar notes
        timestamp created_at
        timestamp updated_at
    }
    
    OrderItem {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal price
    }
    
    Payment {
        int id PK
        varchar payment_id UK
        int order_id FK
        decimal amount
        varchar payment_method
        varchar status
        varchar transaction_id
        timestamp created_at
        timestamp updated_at
    }
    
    BlogCategory {
        int id PK
        varchar name
        varchar slug UK
        varchar description
    }
    
    BlogPost {
        int id PK
        varchar title
        varchar slug UK
        int author_id FK
        int category_id FK
        varchar featured_image
        varchar excerpt
        varchar content
        varchar status
        boolean featured
        timestamp created_at
        timestamp updated_at
        timestamp published_at
    }
    
    BlogComment {
        int id PK
        int post_id FK
        int user_id FK
        varchar content
        timestamp created_at
        boolean is_approved
    }
    
    ConsultationType {
        int id PK
        varchar name
        varchar description
        int duration_minutes
        decimal price
        boolean is_active
    }
    
    TimeSlot {
        int id PK
        int day_of_week
        varchar start_time
        varchar end_time
        boolean is_active
    }
    
    Consultation {
        int id PK
        varchar booking_id UK
        int user_id FK
        int consultation_type_id FK
        varchar full_name
        varchar email
        varchar phone
        varchar date
        varchar time
        varchar message
        varchar status
        timestamp created_at
        timestamp updated_at
    }
```

### Simplified ERD (Minimal Attributes)

If the full ERD above doesn't render, here's a simplified version with only key fields:

```mermaid
erDiagram
    User ||--|| Cart : has
    User ||--o{ Order : places
    User ||--o{ Review : writes
    User ||--o{ BlogPost : authors
    User ||--o{ BlogComment : posts
    User ||--o{ Consultation : books
    
    Category ||--o{ Product : contains
    Product ||--o{ ProductImage : has
    Product ||--o{ Review : receives
    Product ||--o{ CartItem : in
    Product ||--o{ OrderItem : ordered
    
    Cart ||--o{ CartItem : contains
    Order ||--o{ OrderItem : contains
    Order ||--|| Payment : has
    
    BlogCategory ||--o{ BlogPost : categorizes
    BlogPost ||--o{ BlogComment : receives
    ConsultationType ||--o{ Consultation : offers
    
    User {
        int id PK
        varchar username UK
        varchar email UK
    }
    
    Category {
        int id PK
        varchar name UK
        varchar slug UK
    }
    
    Product {
        int id PK
        int category_id FK
        varchar name
        varchar slug UK
        decimal price
    }
    
    ProductImage {
        int id PK
        int product_id FK
    }
    
    Review {
        int id PK
        int product_id FK
        int user_id FK
    }
    
    Cart {
        int id PK
        int user_id FK
    }
    
    CartItem {
        int id PK
        int cart_id FK
        int product_id FK
    }
    
    Order {
        int id PK
        varchar order_number UK
        int user_id FK
    }
    
    OrderItem {
        int id PK
        int order_id FK
        int product_id FK
    }
    
    Payment {
        int id PK
        varchar payment_id UK
        int order_id FK
    }
    
    BlogCategory {
        int id PK
        varchar slug UK
    }
    
    BlogPost {
        int id PK
        int author_id FK
        int category_id FK
    }
    
    BlogComment {
        int id PK
        int post_id FK
        int user_id FK
    }
    
    ConsultationType {
        int id PK
    }
    
    Consultation {
        int id PK
        varchar booking_id UK
        int user_id FK
        int consultation_type_id FK
    }
```

---

## Table Relationships Summary

### Complete Relationship Matrix

| Parent Table | Child Table | Relationship Type | Foreign Key Column | On Delete Behavior | Description |
|--------------|-------------|-------------------|-------------------|-------------------|-------------|
| **User** | Cart | One-to-One (1:1) | `user_id` | CASCADE | Each user has exactly one shopping cart |
| **User** | Order | One-to-Many (1:N) | `user_id` | CASCADE | Users can place multiple orders |
| **User** | Review | One-to-Many (1:N) | `user_id` | CASCADE | Users can write multiple reviews |
| **User** | BlogPost | One-to-Many (1:N) | `author_id` | CASCADE | Users can author multiple blog posts |
| **User** | BlogComment | One-to-Many (1:N) | `user_id` | CASCADE | Users can post multiple comments |
| **User** | Consultation | One-to-Many (1:N) | `user_id` | CASCADE | Users can book multiple consultations |
| **Category** | Product | One-to-Many (1:N) | `category_id` | CASCADE | Categories contain multiple products |
| **Product** | ProductImage | One-to-Many (1:N) | `product_id` | CASCADE | Products can have multiple images |
| **Product** | Review | One-to-Many (1:N) | `product_id` | CASCADE | Products receive multiple reviews |
| **Product** | CartItem | One-to-Many (1:N) | `product_id` | CASCADE | Products can be in multiple carts |
| **Product** | OrderItem | One-to-Many (1:N) | `product_id` | PROTECT | Products appear in order history |
| **Cart** | CartItem | One-to-Many (1:N) | `cart_id` | CASCADE | Carts contain multiple items |
| **Order** | OrderItem | One-to-Many (1:N) | `order_id` | CASCADE | Orders contain multiple items |
| **Order** | Payment | One-to-One (1:1) | `order_id` | CASCADE | Each order has exactly one payment |
| **BlogCategory** | BlogPost | One-to-Many (1:N) | `category_id` | SET_NULL | Blog categories contain posts |
| **BlogPost** | BlogComment | One-to-Many (1:N) | `post_id` | CASCADE | Blog posts receive multiple comments |
| **ConsultationType** | Consultation | One-to-Many (1:N) | `consultation_type_id` | PROTECT | Consultation types have multiple bookings |

### Relationship Cardinality Legend

- **One-to-One (1:1)**: `||--||` - Each record in one table relates to exactly one record in another
- **One-to-Many (1:N)**: `||--o{` - Each record in one table relates to zero or more records in another
- **Many-to-Many (M:N)**: Not used in this project (would use intermediate table)

### On Delete Behavior

- **CASCADE**: When parent record is deleted, child records are automatically deleted
- **PROTECT**: Prevents deletion of parent record if child records exist
- **SET_NULL**: Sets foreign key to NULL when parent record is deleted (requires nullable FK)

---

## Detailed Relationship Descriptions

### 1. User-Centric Relationships

#### User → Cart (1:1)
- **Type:** One-to-One
- **Purpose:** Each user has exactly one shopping cart
- **Implementation:** `OneToOneField` in Cart model
- **Business Rule:** Cart is automatically created when user registers
- **Cascade:** Deleting user deletes their cart

#### User → Order (1:N)
- **Type:** One-to-Many
- **Purpose:** Users can place multiple orders
- **Implementation:** `ForeignKey` in Order model
- **Business Rule:** Orders preserve user information even if user is deleted
- **Cascade:** Deleting user deletes all their orders

#### User → Review (1:N)
- **Type:** One-to-Many
- **Purpose:** Users can review multiple products
- **Implementation:** `ForeignKey` in Review model
- **Constraint:** Unique together (product, user) - one review per product per user
- **Cascade:** Deleting user deletes all their reviews

#### User → BlogPost (1:N)
- **Type:** One-to-Many
- **Purpose:** Users can author multiple blog posts
- **Implementation:** `ForeignKey` in BlogPost model (as `author`)
- **Cascade:** Deleting user deletes all their blog posts

#### User → BlogComment (1:N)
- **Type:** One-to-Many
- **Purpose:** Users can comment on multiple blog posts
- **Implementation:** `ForeignKey` in BlogComment model
- **Cascade:** Deleting user deletes all their comments

#### User → Consultation (1:N)
- **Type:** One-to-Many
- **Purpose:** Users can book multiple consultations
- **Implementation:** `ForeignKey` in Consultation model (nullable for guest bookings)
- **Cascade:** Deleting user deletes all their consultations

### 2. Product Catalog Relationships

#### Category → Product (1:N)
- **Type:** One-to-Many
- **Purpose:** Categories organize products
- **Implementation:** `ForeignKey` in Product model
- **Business Rule:** Products must belong to a category
- **Cascade:** Deleting category deletes all products in that category

#### Product → ProductImage (1:N)
- **Type:** One-to-Many
- **Purpose:** Products can have multiple images
- **Implementation:** `ForeignKey` in ProductImage model
- **Business Rule:** One image can be marked as primary
- **Cascade:** Deleting product deletes all its images

#### Product → Review (1:N)
- **Type:** One-to-Many
- **Purpose:** Products receive reviews from users
- **Implementation:** `ForeignKey` in Review model
- **Constraint:** Unique together (product, user)
- **Cascade:** Deleting product deletes all its reviews

#### Product → CartItem (1:N)
- **Type:** One-to-Many
- **Purpose:** Products can be added to multiple carts
- **Implementation:** `ForeignKey` in CartItem model
- **Constraint:** Unique together (cart, product)
- **Cascade:** Deleting product removes it from all carts

#### Product → OrderItem (1:N)
- **Type:** One-to-Many
- **Purpose:** Products appear in order history
- **Implementation:** `ForeignKey` in OrderItem model
- **Business Rule:** Order items preserve product price at time of purchase
- **Protect:** Cannot delete product if it exists in any order

### 3. Shopping Cart Relationships

#### Cart → CartItem (1:N)
- **Type:** One-to-Many
- **Purpose:** Carts contain multiple items
- **Implementation:** `ForeignKey` in CartItem model
- **Business Rule:** Each cart can have multiple products with quantities
- **Cascade:** Deleting cart deletes all its items

### 4. Order Management Relationships

#### Order → OrderItem (1:N)
- **Type:** One-to-Many
- **Purpose:** Orders contain multiple products
- **Implementation:** `ForeignKey` in OrderItem model
- **Business Rule:** Order items preserve product details at purchase time
- **Cascade:** Deleting order deletes all its items

#### Order → Payment (1:1)
- **Type:** One-to-One
- **Purpose:** Each order has exactly one payment record
- **Implementation:** `OneToOneField` in Payment model
- **Business Rule:** Payment amount should match order total
- **Cascade:** Deleting order deletes its payment

### 5. Blog System Relationships

#### BlogCategory → BlogPost (1:N)
- **Type:** One-to-Many
- **Purpose:** Blog posts are organized by categories
- **Implementation:** `ForeignKey` in BlogPost model (nullable)
- **Business Rule:** Posts can exist without a category
- **Set Null:** Deleting category sets post category to NULL

#### BlogPost → BlogComment (1:N)
- **Type:** One-to-Many
- **Purpose:** Blog posts receive comments from users
- **Implementation:** `ForeignKey` in BlogComment model
- **Business Rule:** Comments can be moderated (is_approved flag)
- **Cascade:** Deleting post deletes all its comments

### 6. Consultation System Relationships

#### ConsultationType → Consultation (1:N)
- **Type:** One-to-Many
- **Purpose:** Consultation types have multiple bookings
- **Implementation:** `ForeignKey` in Consultation model
- **Business Rule:** Consultation types define service details
- **Protect:** Cannot delete consultation type if bookings exist

---

## Visual Relationship Flow

### Hierarchical Structure Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER (Central Entity)                    │
└────────────┬────────────────────────────────────────────────────┘
             │
             ├─────────────────────────────────────────────────────┐
             │                                                     │
    ┌────────▼────────┐                                  ┌─────────▼─────────┐
    │      CART       │                                  │      ORDER        │
    │   (One-to-One)  │                                  │   (One-to-Many)   │
    └────────┬────────┘                                  └─────────┬─────────┘
             │                                                     │
    ┌────────▼────────┐                                  ┌─────────▼─────────┐
    │   CART_ITEM     │                                  │   ORDER_ITEM      │
    │   (One-to-Many) │                                  │   (One-to-Many)   │
    └────────┬────────┘                                  └─────────┬─────────┘
             │                                                     │
             └──────────────────┬──────────────────────────────────┘
                                │
                    ┌───────────▼───────────┐
                    │      PRODUCT          │
                    │   (Many-to-Many via   │
                    │   CartItem/OrderItem) │
                    └───────────┬───────────┘
                                │
                    ┌───────────▼───────────┐
                    │      CATEGORY          │
                    │    (One-to-Many)      │
                    └───────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                         USER (Central Entity)                    │
└────────────┬────────────────────────────────────────────────────┘
             │
             ├─────────────────────────────────────────────────────┐
             │                                                     │
    ┌────────▼────────┐                                  ┌─────────▼─────────┐
    │     REVIEW      │                                  │    BLOG_POST      │
    │   (One-to-Many) │                                  │   (One-to-Many)   │
    └────────┬────────┘                                  └─────────┬─────────┘
             │                                                     │
    ┌────────▼────────┐                                  ┌─────────▼─────────┐
    │     PRODUCT     │                                  │  BLOG_CATEGORY     │
    │   (One-to-Many) │                                  │   (One-to-Many)   │
    └─────────────────┘                                  └───────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                         USER (Central Entity)                    │
└────────────┬────────────────────────────────────────────────────┘
             │
    ┌────────▼────────┐
    │  CONSULTATION   │
    │  (One-to-Many)  │
    └────────┬─────────┘
             │
    ┌────────▼─────────┐
    │ CONSULTATION_TYPE│
    │  (One-to-Many)   │
    └──────────────────┘
```

### Entity Grouping by Domain

```
┌─────────────────────────────────────────────────────────────┐
│                    E-COMMERCE CORE                          │
├─────────────────────────────────────────────────────────────┤
│  User → Cart → CartItem → Product → Category                │
│  User → Order → OrderItem → Product                         │
│  Order → Payment                                            │
│  Product → Review → User                                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    CONTENT MANAGEMENT                       │
├─────────────────────────────────────────────────────────────┤
│  User → BlogPost → BlogCategory                             │
│  BlogPost → BlogComment → User                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    SERVICE BOOKING                          │
├─────────────────────────────────────────────────────────────┤
│  User → Consultation → ConsultationType                      │
│  TimeSlot (Standalone - Available slots)                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    MARKETING & SOCIAL                        │
├─────────────────────────────────────────────────────────────┤
│  Testimonial (Standalone - Homepage testimonials)          │
└─────────────────────────────────────────────────────────────┘
```

---

## Database Tables Overview

### Table Count Summary

| Domain | Tables | Count |
|--------|--------|-------|
| User Management | users | 1 |
| Product Catalog | categories, products, product_images, reviews, testimonials | 5 |
| Shopping Cart | carts, cart_items | 2 |
| Order Management | orders, order_items, payments | 3 |
| Blog System | blog_categories, blog_posts, blog_comments | 3 |
| Consultation | consultation_types, time_slots, consultations | 3 |
| **Total** | | **17** |

### Standalone Tables (No Foreign Keys)

- **testimonials**: Independent testimonials for homepage display
- **time_slots**: Available booking time slots (not directly linked to consultations)

### Key Constraints Summary

#### Unique Constraints
- `users.username` - Unique username
- `users.email` - Unique email
- `categories.name` - Unique category name
- `categories.slug` - Unique category slug
- `products.slug` - Unique product slug
- `reviews(product, user)` - One review per user per product
- `cart_items(cart, product)` - One entry per product per cart
- `orders.order_number` - Unique order number
- `payments.payment_id` - Unique payment ID
- `blog_posts.slug` - Unique blog post slug
- `blog_categories.slug` - Unique blog category slug
- `time_slots(day_of_week, start_time)` - Unique time slot
- `consultations.booking_id` - Unique booking ID

#### Foreign Key Constraints
- All foreign keys are indexed for performance
- Cascade rules ensure data integrity
- PROTECT rules preserve historical data (orders, consultations)

---

## Relationship Patterns

### Pattern 1: User-Centric Design
Most entities relate back to the User table, making user management central to the system.

### Pattern 2: Product Lifecycle
```
Category → Product → CartItem → OrderItem → (Historical Record)
         ↓
    ProductImage
         ↓
      Review
```

### Pattern 3: Order Fulfillment Flow
```
User → Cart → CartItem → Order → OrderItem → Payment
```

### Pattern 4: Content Management
```
BlogCategory → BlogPost → BlogComment
     ↑              ↑
   User          User
```

### Pattern 5: Service Booking
```
ConsultationType → Consultation
       ↑               ↑
    (Standalone)     User (optional)
```

---

## Notes for Developers

### Query Optimization Tips

1. **User Cart**: Use `select_related('cart')` when fetching user with cart
2. **Product Listings**: Use `select_related('category')` for category info
3. **Cart Items**: Use `prefetch_related('items__product')` for cart totals
4. **Order History**: Use `prefetch_related('items__product')` for order details
5. **Blog Posts**: Use `select_related('author', 'category')` for author/category info

### Common Relationship Queries

```python
# Get user's cart with items
user.cart.items.all()

# Get all products in a category
category.products.all()

# Get all reviews for a product
product.reviews.all()

# Get all orders for a user
user.orders.all()

# Get payment for an order
order.payment

# Get all blog posts by author
user.blog_posts.all()

# Get all consultations for a user
user.consultations.all()
```

---

## ERD Tools Compatibility

This ERD is designed to work with:
- **Mermaid.js** - Renders in GitHub, GitLab, and many documentation tools
- **dbdiagram.io** - Can import Mermaid syntax
- **Draw.io** - Can be manually recreated using this as reference
- **Lucidchart** - Can be imported or manually created

### Export Formats

To use this ERD in other tools:
1. Copy the Mermaid code block
2. Paste into Mermaid Live Editor: https://mermaid.live
3. Export as PNG, SVG, or PDF
4. Or import into database design tools

---

## Version History

- **v1.0** (January 2026) - Initial ERD documentation created
  - All 17 tables documented
  - Complete relationship mapping
  - Visual diagrams included

---

## References

- Django ORM Documentation: https://docs.djangoproject.com/en/stable/topics/db/models/
- PostgreSQL Foreign Keys: https://www.postgresql.org/docs/current/ddl-constraints.html
- Mermaid ERD Syntax: https://mermaid.js.org/syntax/entityRelationshipDiagram.html

---

**Document Maintained By:** Development Team  
**For Questions:** Refer to DATA_MODEL_DOCUMENTATION.md for detailed field specifications