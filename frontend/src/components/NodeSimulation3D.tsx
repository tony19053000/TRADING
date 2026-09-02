import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';

interface StrategyDistribution {
  aggressive?: number;
  patient?: number;
  adaptive?: number;
  alternative?: number;
  [key: string]: number | undefined;
}

interface NodeSimulation3DProps {
  distribution?: StrategyDistribution;
  selectedStrategy?: string;
}

export const NodeSimulation3D: React.FC<NodeSimulation3DProps> = ({ distribution, selectedStrategy }) => {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const width = container.clientWidth || window.innerWidth;
    const height = container.clientHeight || window.innerHeight;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(window.devicePixelRatio || 1);

    container.appendChild(renderer.domElement);

    const group = new THREE.Group();
    scene.add(group);

    const NODE_COUNT = 1000;
    const nodes: THREE.Mesh[] = [];
    const nodeGeometry = new THREE.SphereGeometry(0.03, 8, 8);

    const colors: Record<string, THREE.Color> = {
      aggressive: new THREE.Color(0xff4d4d),
      patient: new THREE.Color(0x4d79ff),
      adaptive: new THREE.Color(0x00f0ff),
      alternative: new THREE.Color(0xbf4dff),
      neutral: new THREE.Color(0x333333)
    };

    // Calculate node strategies from distribution prop or fallback
    const strategiesPool: string[] = [];
    if (distribution && Object.keys(distribution).length > 0) {
      Object.entries(distribution).forEach(([strat, count]) => {
        const c = count || 0;
        for (let k = 0; k < c; k++) {
          strategiesPool.push(strat.toLowerCase());
        }
      });
    }

    for (let i = 0; i < NODE_COUNT; i++) {
      let strategy = 'neutral';
      if (strategiesPool.length > i) {
        strategy = strategiesPool[i];
      } else {
        strategy = Math.random() > 0.7 ? 'adaptive' : 'neutral';
      }

      const matColor = colors[strategy] || colors.neutral;
      const material = new THREE.MeshBasicMaterial({
        color: matColor,
        transparent: true,
        opacity: 0.6
      });
      const mesh = new THREE.Mesh(nodeGeometry, material);

      const phi = Math.acos(-1 + (2 * i) / NODE_COUNT);
      const theta = Math.sqrt(NODE_COUNT * Math.PI) * phi;
      const r = 3 + Math.random() * 2;

      mesh.position.set(
        r * Math.cos(theta) * Math.sin(phi),
        r * Math.sin(theta) * Math.sin(phi),
        r * Math.cos(phi)
      );

      mesh.userData = {
        origin: mesh.position.clone(),
        strategy: strategy,
        speed: 0.01 + Math.random() * 0.02
      };

      nodes.push(mesh);
      group.add(mesh);
    }

    // Lines between nearby nodes
    const lineMaterial = new THREE.LineBasicMaterial({ color: 0x00f0ff, transparent: true, opacity: 0.1 });
    const lineGeometry = new THREE.BufferGeometry();
    const linePositions: number[] = [];

    for (let i = 0; i < NODE_COUNT; i += 10) {
      for (let j = 0; j < 5; j++) {
        const targetIdx = Math.floor(Math.random() * NODE_COUNT);
        linePositions.push(nodes[i].position.x, nodes[i].position.y, nodes[i].position.z);
        linePositions.push(nodes[targetIdx].position.x, nodes[targetIdx].position.y, nodes[targetIdx].position.z);
      }
    }
    lineGeometry.setAttribute('position', new THREE.Float32BufferAttribute(linePositions, 3));
    const lines = new THREE.LineSegments(lineGeometry, lineMaterial);
    group.add(lines);

    camera.position.z = 8;

    let animId: number;
    const animate = () => {
      animId = requestAnimationFrame(animate);

      group.rotation.y += 0.002;
      group.rotation.x += 0.001;

      const activeWinningStrat = (selectedStrategy || 'adaptive').toLowerCase();

      nodes.forEach((node) => {
        const time = Date.now() * 0.001;
        node.position.y = node.userData.origin.y + Math.sin(time + node.userData.origin.x) * 0.2;

        if (node.userData.strategy === activeWinningStrat) {
          (node.material as THREE.MeshBasicMaterial).opacity = 0.5 + Math.sin(time * 3.0) * 0.4;
          node.scale.setScalar(1.0 + Math.sin(time * 3.0) * 0.2);
        }
      });

      renderer.render(scene, camera);
    };

    const handleResize = () => {
      if (!container) return;
      const w = container.clientWidth || window.innerWidth;
      const h = container.clientHeight || window.innerHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };

    window.addEventListener('resize', handleResize);
    animate();

    return () => {
      window.removeEventListener('resize', handleResize);
      cancelAnimationFrame(animId);
      if (renderer.domElement && container.contains(renderer.domElement)) {
        container.removeChild(renderer.domElement);
      }
      renderer.dispose();
    };
  }, [distribution, selectedStrategy]);

  return <div id="threejs-container-ANIMATION_14" ref={containerRef} style={{ width: '100%', height: '100%' }} />;
};
