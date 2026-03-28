document.addEventListener('DOMContentLoaded', () => {
    
    // 1. Scroll-Driven Video Panning & Zooming
    const video = document.getElementById('bg-video');
    const sections = Array.from(document.querySelectorAll('.cinematic-section'));
    
    // The video is a collage grid. We need to pan into specific frames natively based on scroll section index.
    // Index 0: Globe (left 50%, full height) -> origin 25% 50%, scale 2
    // Index 1: City (top row, mid left) -> origin 62.5% 16.6%, scale 4
    // Index 2: Workspace (top row, far right) -> origin 87.5% 16.6%, scale 4
    // Index 3: Network (mid row, far right) -> origin 87.5% 50%, scale 4
    // Index 4: Mobile (bot row, mid left) -> origin 62.5% 83.3%, scale 4
    // Index 5: Success (bot row, far right) -> origin 87.5% 83.3%, scale 4
    
    const keyframes = [
        { x: 25, y: 50, scale: 2 },
        { x: 62.5, y: 16.6, scale: 4.5 },
        { x: 87.5, y: 16.6, scale: 4.5 },
        { x: 87.5, y: 50, scale: 4.5 },
        { x: 62.5, y: 83.3, scale: 4.5 },
        { x: 87.5, y: 83.3, scale: 4.5 }
    ];

    let currentX = 25, currentY = 50, currentScale = 2;
    let targetX = 25, targetY = 50, targetScale = 2;
    let ease = 0.05;

    // Start video loop (since it's a dynamic collage, playing continuously makes it feel alive)
    video.play().catch(() => {
        // Handle autoplay policy 
        console.log("Autoplay prevented, requires user interaction first.");
    });
    
    function smoothPan() {
        // Calculate which section is most visible
        const scrollY = window.scrollY;
        const windowHeight = window.innerHeight;
        
        let index = 0;
        let progress = 0;

        // Iterate through sections to find the dominant one
        for (let i = 0; i < sections.length; i++) {
            const rect = sections[i].getBoundingClientRect();
            // A section is completely 'active' when it's near the center
            if (rect.top <= windowHeight / 2 && rect.bottom >= windowHeight / 2) {
                index = i;
                break;
            } else if (rect.top > windowHeight / 2 && i > 0) {
                // We are transitioning between i-1 and i
                index = i - 1;
                // Calculate blend progress between index and i based on rect top distance
                const diff = rect.top - windowHeight / 2;
                progress = 1 - (diff / (windowHeight / 2));
                // Clamp progress
                progress = Math.max(0, Math.min(1, progress));
                // Smooth blend using ease-in-out formula
                progress = progress * progress * (3 - 2 * progress);
                break;
            }
        }

        // Apply fallback for bottom of page
        if (index >= keyframes.length - 1) {
            index = keyframes.length - 1;
            progress = 0;
        }

        const currentFrame = keyframes[index];
        const nextFrame = keyframes[index + 1] || currentFrame;

        targetX = currentFrame.x + (nextFrame.x - currentFrame.x) * progress;
        targetY = currentFrame.y + (nextFrame.y - currentFrame.y) * progress;
        targetScale = currentFrame.scale + (nextFrame.scale - currentFrame.scale) * progress;

        // LERP
        currentX += (targetX - currentX) * ease;
        currentY += (targetY - currentY) * ease;
        currentScale += (targetScale - currentScale) * ease;

        // Calculate translate percentages
        // To center a point (X, Y) percent, we push the video by (50 - X) percent and (50 - Y) percent
        const translateX = 50 - currentX;
        const translateY = 50 - currentY;

        video.style.transformOrigin = `50% 50%`;
        video.style.transform = `translate(${translateX}%, ${translateY}%) scale(${currentScale})`;

        requestAnimationFrame(smoothPan);
    }
    
    // Start animation loop
    requestAnimationFrame(smoothPan);
    
    // Ensure video is playing inline (essential for iOS Safari constraints)
    video.setAttribute('playsinline', '');
    video.setAttribute('muted', '');
    video.muted = true;


    // 2. Intersection Observer for Text Fade-Ins
    const observerOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.15 // trigger when 15% is visible
    };
    
    const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                // Optional: Unobserve if you want it to only fade in once
                // observer.unobserve(entry.target);
            } else {
                // Remove to allow re-animating when scrolling back up
                entry.target.classList.remove('visible');
            }
        });
    }, observerOptions);

    // Grab all cinematic content containers
    document.querySelectorAll('.cinematic-section .content').forEach(el => {
        observer.observe(el);
    });
    
    // Navbar Glass Effect on Scroll
    const navbar = document.querySelector('.navbar');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.style.background = 'rgba(5, 5, 10, 0.7)';
            navbar.style.backdropFilter = 'blur(15px)';
            navbar.style.borderBottom = '1px solid rgba(255,255,255,0.1)';
        } else {
            navbar.style.background = 'transparent';
            navbar.style.backdropFilter = 'none';
            navbar.style.borderBottom = '1px solid transparent';
        }
    });

});
