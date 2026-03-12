import React from 'react';

const ProductCard = ({ listing, onAddToCart }) => {
    return (
        <div className="card" style={styles.card}>
            <div style={styles.imageContainer}>
                <div style={styles.placeholder}>
                    <span style={styles.icon}>🌾</span>
                </div>
            </div>

            <div style={styles.content}>
                <h3 style={styles.title}>{listing.product_name}</h3>

                <div style={styles.details}>
                    <div style={styles.quantity}>
                        📦 {listing.quantity} {listing.unit} उपलब्ध
                    </div>
                    <div style={styles.location}>
                        📍 {listing.location_landmark}
                    </div>
                </div>

                <div style={styles.seller}>
                    <span>किसान / Farmer: {listing.seller_name}</span>
                </div>

                <div style={styles.priceRow}>
                    <div style={styles.price}>
                        <span style={styles.priceLabel}>मूल्य / Price</span>
                        <span style={styles.priceAmount}>₹{listing.final_price}</span>
                        <span style={styles.priceUnit}>/{listing.unit}</span>
                    </div>

                    <button
                        onClick={() => onAddToCart(listing)}
                        className="btn-primary"
                        style={styles.addButton}
                    >
                        + जोड़ें
                    </button>
                </div>
            </div>
        </div>
    );
};

const styles = {
    card: {
        overflow: 'hidden',
        cursor: 'pointer',
        transition: 'all var(--transition-base)',
    },
    imageContainer: {
        width: '100%',
        paddingTop: '66.67%', // 3:2 aspect ratio
        position: 'relative',
        background: 'linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%)',
    },
    placeholder: {
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
    },
    icon: {
        fontSize: '4rem',
    },
    content: {
        padding: '1rem',
    },
    title: {
        fontSize: '1.25rem',
        marginBottom: '0.75rem',
        color: 'var(--color-text-primary)',
    },
    details: {
        marginBottom: '0.75rem',
        fontSize: '0.875rem',
        color: 'var(--color-text-secondary)',
    },
    quantity: {
        marginBottom: '0.25rem',
    },
    location: {
        marginBottom: '0.25rem',
    },
    seller: {
        fontSize: '0.75rem',
        color: 'var(--color-text-muted)',
        marginBottom: '1rem',
    },
    priceRow: {
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        paddingTop: '1rem',
        borderTop: '1px solid var(--color-surface-dark)',
    },
    price: {
        display: 'flex',
        flexDirection: 'column',
    },
    priceLabel: {
        fontSize: '0.75rem',
        color: 'var(--color-text-secondary)',
    },
    priceAmount: {
        fontSize: '1.5rem',
        fontWeight: '700',
        color: 'var(--color-primary)',
    },
    priceUnit: {
        fontSize: '0.875rem',
        color: 'var(--color-text-secondary)',
    },
    addButton: {
        padding: '0.5rem 1rem',
        fontSize: '0.875rem',
    },
};

export default ProductCard;
