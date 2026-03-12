import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { logisticsAPI, handleAPIError } from '../services/api';

const LogisticsDashboard = () => {
    const [jobs, setJobs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [scanningJobId, setScanningJobId] = useState(null);
    const [qrInput, setQrInput] = useState('');
    const navigate = useNavigate();

    const driverPhone = localStorage.getItem('userPhone');
    const driverName = localStorage.getItem('userName') || `Driver ${driverPhone?.slice(-4)}`;

    useEffect(() => {
        fetchJobs();
    }, []);

    const fetchJobs = async () => {
        try {
            setLoading(true);
            const response = await logisticsAPI.getJobs(driverPhone, 'assigned');
            setJobs(response.data);
        } catch (error) {
            console.error('Error fetching jobs:', error);
            alert(handleAPIError(error));
        } finally {
            setLoading(false);
        }
    };

    const optimizeRoute = async () => {
        try {
            const response = await logisticsAPI.optimizeRoute(driverPhone);
            alert('✅ रूट ऑप्टिमाइज़ किया गया! / Route optimized!');
            fetchJobs();
        } catch (error) {
            alert(handleAPIError(error));
        }
    };

    const handleScanQR = async (jobId) => {
        if (!qrInput.trim()) {
            alert('कृपया QR कोड स्कैन करें / Please scan QR code');
            return;
        }

        try {
            await logisticsAPI.scanQR(jobId, qrInput);
            alert('✅ QR कोड वेरिफाई हुआ! / QR code verified!');
            setScanningJobId(null);
            setQrInput('');
            fetchJobs();
        } catch (error) {
            alert(handleAPIError(error));
        }
    };

    const updateJobStatus = async (jobId, status) => {
        try {
            await logisticsAPI.updateJobStatus(jobId, status);
            alert('स्टेटस अपडेट किया गया / Status updated');
            fetchJobs();
        } catch (error) {
            alert(handleAPIError(error));
        }
    };

    const startNavigation = (job) => {
        // Generate Google Maps URL
        const destination = job.pickup_latitude && job.pickup_longitude
            ? `${job.pickup_latitude},${job.pickup_longitude}`
            : encodeURIComponent(job.pickup_landmark);

        const mapsUrl = `https://www.google.com/maps/dir/?api=1&destination=${destination}`;
        window.open(mapsUrl, '_blank');
    };

    const handleLogout = () => {
        localStorage.clear();
        navigate('/login');
    };

    const getStatusColor = (status) => {
        const colors = {
            'assigned': 'var(--color-warning)',
            'in_progress': 'var(--color-info)',
            'completed': 'var(--color-success)',
            'failed': 'var(--color-error)',
        };
        return colors[status?.toLowerCase()] || 'var(--color-text-secondary)';
    };

    if (loading) {
        return (
            <div style={styles.loadingContainer}>
                <div className="spinner"></div>
                <p>लोड हो रहा है... / Loading...</p>
            </div>
        );
    }

    return (
        <div style={styles.container}>
            {/* Header */}
            <header style={styles.header}>
                <div className="container flex justify-between items-center">
                    <div>
                        <h1 style={styles.logo}>🚚 GramShree</h1>
                        <p style={styles.subtitle}>नमस्ते, {driverName}</p>
                    </div>
                    <button onClick={handleLogout} className="btn-outline" style={{ color: 'white' }}>
                        बाहर जाएं / Logout
                    </button>
                </div>
            </header>

            <div className="container" style={styles.main}>
                {/* Stats */}
                <div className="grid grid-3" style={styles.statsGrid}>
                    <div className="card" style={styles.statCard}>
                        <div style={styles.statNumber}>{jobs.length}</div>
                        <div style={styles.statLabel}>आज के पिकअप / Today's Pickups</div>
                    </div>
                    <div className="card" style={styles.statCard}>
                        <div style={styles.statNumber}>
                            {jobs.filter(j => j.qr_scanned).length}
                        </div>
                        <div style={styles.statLabel}>पूरे हुए / Completed</div>
                    </div>
                    <div className="card" style={styles.statCard}>
                        <div style={styles.statNumber}>
                            {jobs.length - jobs.filter(j => j.qr_scanned).length}
                        </div>
                        <div style={styles.statLabel}>बाकी / Remaining</div>
                    </div>
                </div>

                {/* Action Buttons */}
                <div className="flex gap-md" style={styles.actions}>
                    <button onClick={optimizeRoute} className="btn-primary">
                        🗺️ रूट ऑप्टिमाइज़ करें / Optimize Route
                    </button>
                    {jobs.length > 0 && jobs[0].pickup_latitude && (
                        <button onClick={() => startNavigation(jobs[0])} className="btn-secondary">
                            🧭 नेविगेशन शुरू करें / Start Navigation
                        </button>
                    )}
                </div>

                {/* Jobs List */}
                <div>
                    <h2>मेरे पिकअप / My Pickups</h2>
                    {jobs.length === 0 ? (
                        <div className="card" style={styles.emptyState}>
                            <p>आज कोई पिकअप नहीं है / No pickups for today</p>
                        </div>
                    ) : (
                        <div style={styles.jobsList}>
                            {jobs.map((job, index) => (
                                <div key={job.id} className="card" style={styles.jobCard}>
                                    <div className="flex justify-between items-center">
                                        <div style={styles.jobHeader}>
                                            <span style={styles.sequence}>#{job.sequence_order || index + 1}</span>
                                            <h3>{job.product_name}</h3>
                                        </div>
                                        <span
                                            className="badge"
                                            style={{
                                                background: `${getStatusColor(job.status)}20`,
                                                color: getStatusColor(job.status)
                                            }}
                                        >
                                            {job.qr_scanned ? '✓ स्कैन किया' : 'बाकी'}
                                        </span>
                                    </div>

                                    <div style={styles.jobDetails}>
                                        <div style={styles.detailRow}>
                                            <span>📦 मात्रा:</span>
                                            <span>{job.quantity}</span>
                                        </div>
                                        <div style={styles.detailRow}>
                                            <span>📍 स्थान:</span>
                                            <span>{job.pickup_landmark}</span>
                                        </div>
                                        <div style={styles.detailRow}>
                                            <span>🔢 ऑर्डर ID:</span>
                                            <span>#{job.order_id}</span>
                                        </div>
                                    </div>

                                    {!job.qr_scanned && (
                                        <div style={styles.actions}>
                                            {scanningJobId === job.id ? (
                                                <div style={styles.qrScanner}>
                                                    <input
                                                        type="text"
                                                        value={qrInput}
                                                        onChange={(e) => setQrInput(e.target.value)}
                                                        placeholder="QR कोड स्कैन करें या टाइप करें"
                                                        style={styles.qrInput}
                                                        autoFocus
                                                    />
                                                    <button
                                                        onClick={() => handleScanQR(job.id)}
                                                        className="btn-primary"
                                                    >
                                                        वेरिफाई / Verify
                                                    </button>
                                                    <button
                                                        onClick={() => setScanningJobId(null)}
                                                        className="btn-outline"
                                                    >
                                                        रद्द करें
                                                    </button>
                                                </div>
                                            ) : (
                                                <div className="flex gap-md">
                                                    <button
                                                        onClick={() => setScanningJobId(job.id)}
                                                        className="btn-primary"
                                                    >
                                                        📷 QR स्कैन करें / Scan QR
                                                    </button>
                                                    <button
                                                        onClick={() => startNavigation(job)}
                                                        className="btn-secondary"
                                                    >
                                                        🗺️ नेविगेट करें / Navigate
                                                    </button>
                                                </div>
                                            )}
                                        </div>
                                    )}

                                    {job.qr_scanned && (
                                        <div style={styles.completedBanner}>
                                            ✅ पिकअप पूरा हुआ / Pickup Completed
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

const styles = {
    container: {
        minHeight: '100vh',
        background: 'var(--color-background)',
    },
    header: {
        background: 'linear-gradient(135deg, #795548 0%, #5D4037 100%)',
        color: 'white',
        padding: '1.5rem 0',
        marginBottom: '2rem',
    },
    logo: {
        fontSize: '1.5rem',
        marginBottom: '0',
    },
    subtitle: {
        fontSize: '0.875rem',
        opacity: 0.9,
    },
    main: {
        paddingBottom: '3rem',
    },
    statsGrid: {
        marginBottom: '2rem',
    },
    statCard: {
        textAlign: 'center',
    },
    statNumber: {
        fontSize: '2rem',
        fontWeight: '700',
        color: 'var(--color-accent)',
        marginBottom: '0.5rem',
    },
    statLabel: {
        fontSize: '0.875rem',
        color: 'var(--color-text-secondary)',
    },
    actions: {
        marginBottom: '2rem',
    },
    emptyState: {
        textAlign: 'center',
        padding: '3rem',
        color: 'var(--color-text-secondary)',
    },
    jobsList: {
        display: 'flex',
        flexDirection: 'column',
        gap: '1rem',
        marginTop: '1rem',
    },
    jobCard: {
        borderLeft: '4px solid var(--color-accent)',
    },
    jobHeader: {
        display: 'flex',
        alignItems: 'center',
        gap: '0.75rem',
    },
    sequence: {
        width: '32px',
        height: '32px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'var(--color-accent)',
        color: 'white',
        borderRadius: '50%',
        fontWeight: '700',
        fontSize: '0.875rem',
    },
    jobDetails: {
        marginTop: '1rem',
        padding: '1rem',
        background: 'var(--color-surface-dark)',
        borderRadius: 'var(--radius-md)',
    },
    detailRow: {
        display: 'flex',
        justifyContent: 'space-between',
        marginBottom: '0.5rem',
        fontSize: '0.875rem',
    },
    qrScanner: {
        display: 'flex',
        flexDirection: 'column',
        gap: '0.5rem',
        marginTop: '1rem',
    },
    qrInput: {
        padding: '0.75rem',
    },
    completedBanner: {
        marginTop: '1rem',
        padding: '0.75rem',
        background: 'rgba(76, 175, 80, 0.1)',
        color: 'var(--color-success)',
        borderRadius: 'var(--radius-md)',
        textAlign: 'center',
        fontWeight: '600',
    },
    loadingContainer: {
        minHeight: '100vh',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '1rem',
    },
};

export default LogisticsDashboard;
