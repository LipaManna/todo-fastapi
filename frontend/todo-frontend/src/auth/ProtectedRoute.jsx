import { Navigate } from "react-router-dom";
import { useAuth } from "./AuthProvider";

const ProtectedRoute = ({ children }) => {
    const { isAuthenticated, loading } = useAuth();
    
    // Show loading state while checking authentication
    if (loading) {
        return (
                <div>Loading...</div>
        );
    }
    
    // Redirect to login if not authenticated
    if (!isAuthenticated) {
        return <Navigate to="/auth/login" replace />;
    }
    
    // Render protected content if authenticated
    return children;
}

export default ProtectedRoute;