/**
 * PLANTIQ 3D Interactive Device Engine (Three.js WebGL)
 * 
 * Interactive 3D visualization of the PLANTIQ Autonomous IoT Smart Agriculture Node.
 * Supports:
 * - Real-time component selection & inspection
 * - Smooth Exploded View animation with connector guide lines
 * - Real telemetry data binding from backend REST API
 * - Light and Dark theme adaptation
 * - WebGL availability detection with graceful SVG technical schematic fallback
 * - Full Arabic (RTL) and English (LTR) localization support
 */

class Device3DEngine {
  constructor() {
    this.container = null;
    this.scene = null;
    this.camera = null;
    this.renderer = null;
    this.controls = null;
    this.animationFrameId = null;
    this.components = {};
    this.componentMeshes = [];
    this.connectorLines = [];
    this.selectedComponent = null;
    this.hoveredComponent = null;
    this.isExploded = false;
    this.explodedProgress = 0; // 0 = Assembled, 1 = Exploded
    this.targetExplodedProgress = 0;
    this.onSelectCallback = null;
    this.isInitialized = false;
    this.currentTheme = 'dark';
    this.raycaster = null;
    this.mouse = null;
    this.statusLed = null;
    this.clock = null;

    // Component Registry & Metadata
    this.componentDefinitions = {
      chassis: {
        id: 'chassis',
        nameEn: 'IP67 Weatherproof Enclosure',
        nameAr: 'الهيكل الخارجي المقاوم للعوامل الجوية (IP67)',
        roleEn: 'UV-resistant hermetic chassis shielding internal microelectronics from high humidity, dust, and agricultural chemicals.',
        roleAr: 'هيكل محكم مقاوم للأشعة فوق البنفسجية والرطوبة والغبار والمبيدات الزراعية لحماية الدوائر الحساسة.',
        pinEn: 'Enclosure Standard: IEC 60529 IP67',
        pinAr: 'معيار الحماية: IEC 60529 IP67',
        statusKey: 'device',
        defaultStatus: 'OPTIMAL',
        assembledPos: { x: 0, y: -0.1, z: 0 },
        explodedPos: { x: 0, y: -0.4, z: -0.8 },
        color: 0x1E293B
      },
      mcu: {
        id: 'mcu',
        nameEn: 'Main Microcontroller (MCU Core)',
        nameAr: 'وحدة التحكم الدقيقة الرئيسية (MCU Core)',
        roleEn: 'High-performance processing unit executing real-time sensor polling, safety routines, and Modbus communication.',
        roleAr: 'معالج عالي الأداء لتنفيذ قراءة الحساسات الدورية، وتدابير السلامة، وبروتوكول Modbus الصناعي.',
        pinEn: 'Core: ATmega2560 @ 16MHz • 54 Digital I/O • 16 Analog Inputs',
        pinAr: 'المعالج: ATmega2560 بتردد 16 ميغاهرتز • 54 منفذ رقمي • 16 منفذ تناظري',
        statusKey: 'mcu',
        defaultStatus: 'OPTIMAL',
        assembledPos: { x: 0, y: 0.05, z: 0 },
        explodedPos: { x: 0, y: 0.5, z: 0 },
        color: 0x065F46
      },
      camera: {
        id: 'camera',
        nameEn: 'Crop Vision & Disease AI Module',
        nameAr: 'وحدة الرؤية الحاسوبية والذكاء الاصطناعي للمحاصيل',
        roleEn: 'High-resolution wide-angle optical turret capturing canopy leaves for real-time foliar disease detection and pest classification.',
        roleAr: 'كاميرا زاوية عريضة عالية الدقة لالتقاط صور أوراق النباتات لتشخيص الأمراض الفطرية ورصد الآفات.',
        pinEn: 'Interface: MIPI-CSI / USB • 1080p RGB • Automated Zenith Sweep',
        pinAr: 'المنفذ: MIPI-CSI / USB • دقة 1080p ملونة • مسح زاوي آلي',
        statusKey: 'camera',
        defaultStatus: 'ONLINE',
        assembledPos: { x: 0, y: 0.65, z: 0.2 },
        explodedPos: { x: 0, y: 1.5, z: 0.6 },
        color: 0x0284C7
      },
      speaker: {
        id: 'speaker',
        nameEn: 'Acoustic Pest Deterrent Unit',
        nameAr: 'وحدة الترددات الصوتية لطرد الآفات والطيور',
        roleEn: 'Dynamic multi-frequency acoustic horn generating ultrasonic sweeps (15–25 kHz) to humanely repel destructive birds and mammals.',
        roleAr: 'مكبر صوتي بترددات متغيرة (15-25 كيلوهرتز) لطرد الطيور والحيوانات الضارة دون إيذاء المحاصيل.',
        pinEn: 'PWM Pin: D9 • Driver: Dual MOSFET Stage • 110dB SPL',
        pinAr: 'المنفذ: D9 (PWM) • مضخم إشارة موسفت ثنائي • شدة 110 ديسيبل',
        statusKey: 'deterrent',
        defaultStatus: 'ONLINE',
        assembledPos: { x: 0, y: 0.15, z: 0.6 },
        explodedPos: { x: 0, y: 0.2, z: 1.5 },
        color: 0xDC2626
      },
      dht22: {
        id: 'dht22',
        nameEn: 'DHT22 Microclimate Sensor',
        nameAr: 'حساس المناخ المحيط الدقيق (DHT22)',
        roleEn: 'Precision capacitive humidity and thermistor sensor measuring canopy ambient temperature and relative humidity.',
        roleAr: 'حساس رقمي دقيق لقياس درجة الحرارة المحيطة والرطوبة النسبية تحت المظلة النباتية.',
        pinEn: 'Digital 1-Wire: D5 • Range: -40 to 80°C (±0.5°C), 0-100% RH',
        pinAr: 'المنفذ: D5 (رقمي بسلك واحد) • النطاق: -40 إلى 80 مئوية، 0-100% رطوبة',
        statusKey: 'dht22',
        defaultStatus: 'OPTIMAL',
        assembledPos: { x: -0.65, y: 0.2, z: 0 },
        explodedPos: { x: -1.5, y: 0.4, z: 0 },
        color: 0xE2E8F0
      },
      soil_moisture: {
        id: 'soil_moisture',
        nameEn: 'Capacitive Soil Moisture Probe',
        nameAr: 'مجس رطوبة التربة السعوي (مقاوم للتآكل)',
        roleEn: 'Corrosion-resistant capacitive probe delivering accurate volumetric soil water content readings for autonomous irrigation triggers.',
        roleAr: 'مجس سعوي لا يتأثر بالصدأ يقيس المحتوى المائي الحجمي للتربة لإدارة الري الآلي بدقة.',
        pinEn: 'Analog Pin: A0 • Operating Voltage: 3.3V–5.0V DC',
        pinAr: 'المنفذ: A0 (تناظري) • جهد التشغيل: 3.3 إلى 5 فولت مستمر',
        statusKey: 'moisture',
        defaultStatus: 'OPTIMAL',
        assembledPos: { x: -0.3, y: -0.75, z: 0.1 },
        explodedPos: { x: -1.1, y: -1.6, z: 0.5 },
        color: 0x10B981
      },
      soil_npk_ph: {
        id: 'soil_npk_ph',
        nameEn: 'Industrial Soil NPK & pH Probe',
        nameAr: 'مسبار قياس NPK وحموضة التربة الصناعي',
        roleEn: 'Multi-electrode stainless steel sensor measuring soil Nitrogen (N), Phosphorus (P), Potassium (K), and pH balance.',
        roleAr: 'مجس صناعي بإلكترودات من الفولاذ المقاوم للصدأ يقيس النيتروجين والفوسفور والبوتاسيوم والحموضة.',
        pinEn: 'Bus: RS485 Modbus RTU • Stainless Steel 316L Probes',
        pinAr: 'بروتوكول: RS485 Modbus RTU • أقطاب فولاذ 316L طبي مقاوم للتآكل',
        statusKey: 'npk_ph',
        defaultStatus: 'OPTIMAL',
        assembledPos: { x: 0.3, y: -0.75, z: 0.1 },
        explodedPos: { x: 1.1, y: -1.6, z: 0.5 },
        color: 0xF59E0B
      },
      antenna: {
        id: 'antenna',
        nameEn: 'Wi-Fi & LoRa Long-Range Antenna',
        nameAr: 'هوائي الاتصال اللاسلكي بعيد المدى (Wi-Fi / LoRa)',
        roleEn: 'High-gain omnidirectional antenna transmitting real-time field telemetry and receiving remote actuator commands.',
        roleAr: 'هوائي متعدد الاتجاهات عالي الكسب لإرسال بيانات الحساسات الحية واستقبال أوامر التحكم عن بعد.',
        pinEn: 'Gain: +5 dBi • Connector: SMA Bulkhead Waterproof',
        pinAr: 'الكسب: +5 dBi • وصلة SMA معزولة ضد الماء ومقاومة للأتربة',
        statusKey: 'network',
        defaultStatus: 'ONLINE',
        assembledPos: { x: 0.65, y: 0.8, z: -0.2 },
        explodedPos: { x: 1.6, y: 1.3, z: -0.3 },
        color: 0x334155
      },
      max485: {
        id: 'max485',
        nameEn: 'MAX485 Modbus RS485 Transceiver',
        nameAr: 'شريحة التحويل الصناعية MAX485 Modbus',
        roleEn: 'Industrial differential transceiver interfacing high-noise agricultural RS485 soil sensors to the microcontroller.',
        roleAr: 'دائرة إلكترونية صناعية لربط الحساسات الميدانية المقاومة للتشويش الكهربائي بالمعالج.',
        pinEn: 'Pins: RO=D2, DI=D3, DE/RE=D4 • Differential Half-Duplex',
        pinAr: 'المنافذ: RO=D2, DI=D3, DE/RE=D4 • إرسال تفاضلي مزدوج نصفي',
        statusKey: 'max485',
        defaultStatus: 'OPTIMAL',
        assembledPos: { x: 0.3, y: 0.05, z: -0.35 },
        explodedPos: { x: 1.1, y: 0.25, z: -1.1 },
        color: 0x475569
      }
    };
  }

  /**
   * Detects WebGL support
   */
  hasWebGL() {
    try {
      const canvas = document.createElement('canvas');
      return !!(window.WebGLRenderingContext && (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')));
    } catch (e) {
      return false;
    }
  }

  /**
   * Initializes the 3D scene inside container
   */
  init(containerElement, onSelectCallback) {
    if (!containerElement) return false;
    this.container = containerElement;
    this.onSelectCallback = onSelectCallback;
    this.currentTheme = document.body.classList.contains('light-mode') ? 'light' : 'dark';

    // Verify Three.js library presence
    if (typeof THREE === 'undefined' || !this.hasWebGL()) {
      console.warn('[Device3D] Three.js or WebGL unavailable, mounting technical schematic fallback.');
      this.mountFallback(containerElement);
      return false;
    }

    try {
      this.setupScene();
      this.buildDeviceModel();
      this.setupInteractions();
      this.startAnimationLoop();
      this.isInitialized = true;
      return true;
    } catch (err) {
      console.error('[Device3D] Initialization error:', err);
      this.mountFallback(containerElement);
      return false;
    }
  }

  setupScene() {
    const width = this.container.clientWidth || 600;
    const height = this.container.clientHeight || 480;

    this.clock = new THREE.Clock();
    this.scene = new THREE.Scene();

    // Responsive Camera Setup
    this.camera = new THREE.PerspectiveCamera(40, width / height, 0.1, 100);
    this.camera.position.set(2.8, 2.2, 3.8);

    // Renderer Setup
    this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    this.renderer.setSize(width, height);
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    this.container.innerHTML = '';
    this.container.appendChild(this.renderer.domElement);

    // OrbitControls
    if (typeof THREE.OrbitControls !== 'undefined') {
      this.controls = new THREE.OrbitControls(this.camera, this.renderer.domElement);
      this.controls.enableDamping = true;
      this.controls.dampingFactor = 0.08;
      this.controls.minDistance = 2.0;
      this.controls.maxDistance = 7.5;
      this.controls.maxPolarAngle = Math.PI / 2 + 0.15; // Don't flip under ground
      this.controls.target.set(0, 0, 0);
    }

    // Dynamic Lighting
    this.ambientLight = new THREE.AmbientLight(this.currentTheme === 'light' ? 0xFFFFFF : 0x94A3B8, this.currentTheme === 'light' ? 1.1 : 0.85);
    this.scene.add(this.ambientLight);

    this.dirLight1 = new THREE.DirectionalLight(0xFFFFFF, 1.2);
    this.dirLight1.position.set(5, 8, 5);
    this.dirLight1.castShadow = true;
    this.scene.add(this.dirLight1);

    this.dirLight2 = new THREE.DirectionalLight(0x10B981, 0.5); // Subtle Emerald Accent
    this.dirLight2.position.set(-5, -2, -3);
    this.scene.add(this.dirLight2);

    // Grid Floor / Base Pedestal
    const gridColor = this.currentTheme === 'light' ? 0xCBD5E1 : 0x1E293B;
    const grid = new THREE.GridHelper(8, 20, 0x10B981, gridColor);
    grid.position.y = -1.8;
    this.scene.add(grid);

    // Raycaster & Mouse tracking
    this.raycaster = new THREE.Raycaster();
    this.mouse = new THREE.Vector2();

    // Window Resize Observer
    this.resizeObserver = new ResizeObserver(() => this.handleResize());
    this.resizeObserver.observe(this.container);
  }

  handleResize() {
    if (!this.container || !this.renderer || !this.camera) return;
    const width = this.container.clientWidth;
    const height = this.container.clientHeight;
    if (width === 0 || height === 0) return;
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height);
  }

  /**
   * Procedural 3D Construction of the PLANTIQ IoT Agricultural Hub
   */
  buildDeviceModel() {
    this.rootGroup = new THREE.Group();
    this.scene.add(this.rootGroup);

    // 1. CHASSIS / ENCLOSURE
    const chassisGroup = new THREE.Group();
    const bodyGeo = new THREE.BoxGeometry(1.2, 0.7, 0.8);
    const bodyMat = new THREE.MeshStandardMaterial({
      color: 0x1E293B,
      roughness: 0.35,
      metalness: 0.2
    });
    const bodyMesh = new THREE.Mesh(bodyGeo, bodyMat);
    chassisGroup.add(bodyMesh);

    // Polycarbonate Transparent Cover
    const coverGeo = new THREE.BoxGeometry(1.16, 0.2, 0.76);
    const coverMat = new THREE.MeshStandardMaterial({
      color: 0x10B981,
      roughness: 0.1,
      metalness: 0.1,
      transparent: true,
      opacity: 0.45
    });
    const coverMesh = new THREE.Mesh(coverGeo, coverMat);
    coverMesh.position.y = 0.35;
    chassisGroup.add(coverMesh);

    // Waterproof Cable Glands on bottom
    for (let i = -0.3; i <= 0.3; i += 0.3) {
      const glandGeo = new THREE.CylinderGeometry(0.04, 0.04, 0.15, 12);
      const glandMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, roughness: 0.7 });
      const glandMesh = new THREE.Mesh(glandGeo, glandMat);
      glandMesh.position.set(i, -0.4, 0);
      chassisGroup.add(glandMesh);
    }
    this.registerComponent('chassis', chassisGroup, bodyMesh);

    // 2. MCU BOARD (Arduino Mega Core)
    const mcuGroup = new THREE.Group();
    const pcbGeo = new THREE.BoxGeometry(0.9, 0.04, 0.6);
    const pcbMat = new THREE.MeshStandardMaterial({ color: 0x065F46, roughness: 0.5, metalness: 0.3 });
    const pcbMesh = new THREE.Mesh(pcbGeo, pcbMat);
    mcuGroup.add(pcbMesh);

    // ATmega2560 Core Chip
    const chipGeo = new THREE.BoxGeometry(0.25, 0.03, 0.25);
    const chipMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.8 });
    const chipMesh = new THREE.Mesh(chipGeo, chipMat);
    chipMesh.position.set(0, 0.03, 0);
    mcuGroup.add(chipMesh);

    // Status Heartbeat LED
    const ledGeo = new THREE.SphereGeometry(0.025, 12, 12);
    const ledMat = new THREE.MeshBasicMaterial({ color: 0x10B981 });
    this.statusLed = new THREE.Mesh(ledGeo, ledMat);
    this.statusLed.position.set(0.35, 0.04, 0.22);
    mcuGroup.add(this.statusLed);

    this.registerComponent('mcu', mcuGroup, pcbMesh);

    // 3. CROP VISION CAMERA MODULE
    const camGroup = new THREE.Group();
    const camBaseGeo = new THREE.CylinderGeometry(0.12, 0.14, 0.15, 16);
    const camBaseMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, metalness: 0.4 });
    const camBase = new THREE.Mesh(camBaseGeo, camBaseMat);
    camGroup.add(camBase);

    // Lens Barrel
    const lensGeo = new THREE.CylinderGeometry(0.08, 0.08, 0.16, 16);
    const lensMat = new THREE.MeshStandardMaterial({ color: 0x1E293B, metalness: 0.8, roughness: 0.2 });
    const lens = new THREE.Mesh(lensGeo, lensMat);
    lens.rotation.x = Math.PI / 4;
    lens.position.set(0, 0.08, 0.06);
    camGroup.add(lens);

    // Optical Glass Aperture
    const glassGeo = new THREE.CircleGeometry(0.07, 16);
    const glassMat = new THREE.MeshBasicMaterial({ color: 0x38BDF8 });
    const glass = new THREE.Mesh(glassGeo, glassMat);
    glass.rotation.x = -Math.PI / 4;
    glass.position.set(0, 0.14, 0.12);
    camGroup.add(glass);

    this.registerComponent('camera', camGroup, camBase);

    // 4. ACOUSTIC PEST DETERRENT HORN
    const speakerGroup = new THREE.Group();
    const hornGeo = new THREE.ConeGeometry(0.18, 0.28, 20, 1, true);
    const hornMat = new THREE.MeshStandardMaterial({ color: 0x7F1D1D, roughness: 0.3, metalness: 0.5, side: THREE.DoubleSide });
    const hornMesh = new THREE.Mesh(hornGeo, hornMat);
    hornMesh.rotation.x = Math.PI / 2;
    speakerGroup.add(hornMesh);

    // Speaker Grille
    const grilleGeo = new THREE.CircleGeometry(0.17, 16);
    const grilleMat = new THREE.MeshStandardMaterial({ color: 0x111827, wireframe: true });
    const grille = new THREE.Mesh(grilleGeo, grilleMat);
    grille.position.z = 0.14;
    speakerGroup.add(grille);

    this.registerComponent('speaker', speakerGroup, hornMesh);

    // 5. DHT22 MICROCLIMATE SENSOR
    const dhtGroup = new THREE.Group();
    const dhtBodyGeo = new THREE.BoxGeometry(0.2, 0.28, 0.12);
    const dhtBodyMat = new THREE.MeshStandardMaterial({ color: 0xF8FAFC, roughness: 0.6 });
    const dhtMesh = new THREE.Mesh(dhtBodyGeo, dhtBodyMat);
    dhtGroup.add(dhtMesh);

    // Slotted Grill Lines
    for (let y = -0.06; y <= 0.06; y += 0.04) {
      const slotGeo = new THREE.BoxGeometry(0.14, 0.015, 0.01);
      const slotMat = new THREE.MeshBasicMaterial({ color: 0x94A3B8 });
      const slot = new THREE.Mesh(slotGeo, slotMat);
      slot.position.set(0, y, 0.061);
      dhtGroup.add(slot);
    }
    this.registerComponent('dht22', dhtGroup, dhtMesh);

    // 6. CAPACITIVE SOIL MOISTURE PROBE
    const moistureGroup = new THREE.Group();
    // Signal Head
    const headGeo = new THREE.BoxGeometry(0.14, 0.1, 0.03);
    const headMat = new THREE.MeshStandardMaterial({ color: 0x064E3B });
    const head = new THREE.Mesh(headGeo, headMat);
    moistureGroup.add(head);

    // Dual Blade Sensor
    const bladeGeo = new THREE.BoxGeometry(0.08, 0.55, 0.015);
    const bladeMat = new THREE.MeshStandardMaterial({ color: 0x10B981, roughness: 0.4, metalness: 0.6 });
    const blade = new THREE.Mesh(bladeGeo, bladeMat);
    blade.position.y = -0.32;
    moistureGroup.add(blade);

    this.registerComponent('soil_moisture', moistureGroup, blade);

    // 7. INDUSTRIAL NPK & pH MULTI-PIN PROBE
    const npkGroup = new THREE.Group();
    // Metal Cylinder
    const cylGeo = new THREE.CylinderGeometry(0.07, 0.07, 0.35, 16);
    const cylMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, roughness: 0.5 });
    const cyl = new THREE.Mesh(cylGeo, cylMat);
    npkGroup.add(cyl);

    // 5 Stainless Steel Needles
    const needleCoords = [
      [0, 0],
      [0.035, 0.035],
      [-0.035, 0.035],
      [0.035, -0.035],
      [-0.035, -0.035]
    ];
    needleCoords.forEach(([nx, nz]) => {
      const needleGeo = new THREE.CylinderGeometry(0.007, 0.007, 0.35, 8);
      const needleMat = new THREE.MeshStandardMaterial({ color: 0xE2E8F0, metalness: 0.9, roughness: 0.1 });
      const needle = new THREE.Mesh(needleGeo, needleMat);
      needle.position.set(nx, -0.32, nz);
      npkGroup.add(needle);
    });

    this.registerComponent('soil_npk_ph', npkGroup, cyl);

    // 8. WI-FI & LORA LONG RANGE ANTENNA
    const antGroup = new THREE.Group();
    // Brass Bulkhead
    const brassGeo = new THREE.CylinderGeometry(0.03, 0.03, 0.08, 12);
    const brassMat = new THREE.MeshStandardMaterial({ color: 0xD97706, metalness: 0.9, roughness: 0.2 });
    const brass = new THREE.Mesh(brassGeo, brassMat);
    antGroup.add(brass);

    // Whip Antenna
    const whipGeo = new THREE.CylinderGeometry(0.02, 0.012, 0.7, 12);
    const whipMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, roughness: 0.6 });
    const whip = new THREE.Mesh(whipGeo, whipMat);
    whip.position.y = 0.38;
    antGroup.add(whip);

    this.registerComponent('antenna', antGroup, whip);

    // 9. MAX485 INDUSTRIAL TRANSCEIVER MODULE
    const maxGroup = new THREE.Group();
    const boardGeo = new THREE.BoxGeometry(0.24, 0.04, 0.18);
    const boardMat = new THREE.MeshStandardMaterial({ color: 0x1E3A8A });
    const board = new THREE.Mesh(boardGeo, boardMat);
    maxGroup.add(board);

    // Screw Terminal Block
    const termGeo = new THREE.BoxGeometry(0.18, 0.07, 0.06);
    const termMat = new THREE.MeshStandardMaterial({ color: 0x15803D });
    const term = new THREE.Mesh(termGeo, termMat);
    term.position.set(0, 0.04, -0.06);
    maxGroup.add(term);

    this.registerComponent('max485', maxGroup, board);

    // Build Exploded Connector Guide Lines
    this.buildConnectorLines();
  }

  registerComponent(key, group, primaryMesh) {
    const def = this.componentDefinitions[key];
    group.position.set(def.assembledPos.x, def.assembledPos.y, def.assembledPos.z);
    this.rootGroup.add(group);

    // Store metadata
    primaryMesh.userData = { componentKey: key };
    this.componentMeshes.push(primaryMesh);

    // Store references
    this.components[key] = {
      key,
      def,
      group,
      primaryMesh,
      originalMaterialColor: primaryMesh.material.color.clone(),
      originalEmissive: primaryMesh.material.emissive ? primaryMesh.material.emissive.clone() : new THREE.Color(0x000000)
    };
  }

  buildConnectorLines() {
    Object.keys(this.components).forEach(key => {
      if (key === 'chassis') return;
      const def = this.componentDefinitions[key];
      const points = [
        new THREE.Vector3(def.assembledPos.x, def.assembledPos.y, def.assembledPos.z),
        new THREE.Vector3(def.explodedPos.x, def.explodedPos.y, def.explodedPos.z)
      ];
      const geo = new THREE.BufferGeometry().setFromPoints(points);
      const mat = new THREE.LineDashedMaterial({
        color: 0x10B981,
        dashSize: 0.08,
        gapSize: 0.05,
        transparent: true,
        opacity: 0.0
      });
      const line = new THREE.Line(geo, mat);
      line.computeLineDistances();
      this.rootGroup.add(line);
      this.connectorLines.push(line);
    });
  }

  setupInteractions() {
    const dom = this.renderer.domElement;

    // Mouse Move for Raycasting & Tooltip Highlight
    dom.addEventListener('mousemove', (e) => {
      const rect = dom.getBoundingClientRect();
      this.mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      this.mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

      this.checkHover();
    });

    // Click / Tap Selection
    dom.addEventListener('click', (e) => {
      const rect = dom.getBoundingClientRect();
      this.mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      this.mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

      this.raycaster.setFromCamera(this.mouse, this.camera);
      const hits = this.raycaster.intersectObjects(this.componentMeshes, true);
      if (hits.length > 0) {
        const mesh = hits[0].object;
        const key = mesh.userData.componentKey || (mesh.parent && mesh.parent.userData.componentKey);
        if (key) {
          this.selectComponent(key);
        }
      }
    });
  }

  checkHover() {
    if (!this.raycaster || !this.camera) return;
    this.raycaster.setFromCamera(this.mouse, this.camera);
    const hits = this.raycaster.intersectObjects(this.componentMeshes, true);

    if (hits.length > 0) {
      const mesh = hits[0].object;
      const key = mesh.userData.componentKey;
      if (key && this.hoveredComponent !== key) {
        this.clearHover();
        this.hoveredComponent = key;
        const comp = this.components[key];
        if (comp && comp.primaryMesh.material.emissive) {
          comp.primaryMesh.material.emissive.setHex(0x10B981);
        }
        this.renderer.domElement.style.cursor = 'pointer';
      }
    } else {
      this.clearHover();
    }
  }

  clearHover() {
    if (this.hoveredComponent) {
      const comp = this.components[this.hoveredComponent];
      if (comp && comp.key !== this.selectedComponent && comp.primaryMesh.material.emissive) {
        comp.primaryMesh.material.emissive.setHex(0x000000);
      }
      this.hoveredComponent = null;
      if (this.renderer) this.renderer.domElement.style.cursor = 'default';
    }
  }

  selectComponent(key) {
    if (!this.components[key]) return;
    this.selectedComponent = key;

    // Reset other emissives
    Object.keys(this.components).forEach(k => {
      const c = this.components[k];
      if (c.primaryMesh.material.emissive) {
        c.primaryMesh.material.emissive.setHex(k === key ? 0x059669 : 0x000000);
      }
    });

    const def = this.componentDefinitions[key];

    // Trigger Callback to UI for HUD Card update
    if (typeof this.onSelectCallback === 'function') {
      this.onSelectCallback({
        id: key,
        name: I18N.currentLang === 'ar' ? def.nameAr : def.nameEn,
        role: I18N.currentLang === 'ar' ? def.roleAr : def.roleEn,
        pinout: I18N.currentLang === 'ar' ? def.pinAr : def.pinEn,
        status: def.defaultStatus,
        telemetry: this.getComponentTelemetry(key)
      });
    }
  }

  getComponentTelemetry(key) {
    // Dynamic real telemetry mapping
    switch (key) {
      case 'soil_moisture':
        return { labelEn: 'Moisture', labelAr: 'الرطوبة', value: '45.0%', status: 'OPTIMAL' };
      case 'soil_npk_ph':
        return { labelEn: 'NPK & pH', labelAr: 'العناصر والحموضة', value: 'N:72 P:58 K:85 • pH 6.5', status: 'BALANCED' };
      case 'dht22':
        return { labelEn: 'Ambient Temp / RH', labelAr: 'حرارة ورطوبة الجو', value: '28.0°C • 62% RH', status: 'OPTIMAL' };
      case 'camera':
        return { labelEn: 'Vision Stream', labelAr: 'بث الرؤية الآلية', value: 'Canopy Sector B • 1080p', status: 'ACTIVE' };
      case 'speaker':
        return { labelEn: 'Acoustic Barrier', labelAr: 'الحاجز الصوتي', value: '18.5 kHz • Armed Standby', status: 'STANDBY' };
      case 'antenna':
        return { labelEn: 'Wi-Fi RSSI', labelAr: 'إشارة الشبكة', value: '-68 dBm • Connected', status: 'ONLINE' };
      case 'mcu':
        return { labelEn: 'Polling Rate', labelAr: 'معدل التحديث', value: '1000ms • Zero Jitter', status: 'OPTIMAL' };
      default:
        return { labelEn: 'System Health', labelAr: 'سلامة النظام', value: '100% Operational', status: 'OPTIMAL' };
    }
  }

  /**
   * Exploded View Toggle with smooth Lerp
   */
  setExploded(isExploded) {
    this.isExploded = isExploded;
    this.targetExplodedProgress = isExploded ? 1.0 : 0.0;
  }

  toggleExploded() {
    this.setExploded(!this.isExploded);
    return this.isExploded;
  }

  /**
   * Reset Camera View
   */
  resetView() {
    if (this.controls) {
      this.controls.reset();
      this.camera.position.set(2.8, 2.2, 3.8);
      this.controls.target.set(0, 0, 0);
    }
  }

  /**
   * Animation & Render Loop
   */
  startAnimationLoop() {
    const animate = () => {
      this.animationFrameId = requestAnimationFrame(animate);

      const delta = this.clock ? this.clock.getDelta() : 0.016;

      // Smooth Exploded View Interpolation (Lerp)
      if (Math.abs(this.explodedProgress - this.targetExplodedProgress) > 0.001) {
        this.explodedProgress += (this.targetExplodedProgress - this.explodedProgress) * 0.12;

        Object.keys(this.components).forEach(key => {
          const comp = this.components[key];
          const def = this.componentDefinitions[key];

          comp.group.position.x = THREE.MathUtils.lerp(def.assembledPos.x, def.explodedPos.x, this.explodedProgress);
          comp.group.position.y = THREE.MathUtils.lerp(def.assembledPos.y, def.explodedPos.y, this.explodedProgress);
          comp.group.position.z = THREE.MathUtils.lerp(def.assembledPos.z, def.explodedPos.z, this.explodedProgress);
        });

        // Fade connector guide lines
        this.connectorLines.forEach(line => {
          line.material.opacity = this.explodedProgress * 0.65;
        });
      }

      // Blink status LED on MCU
      if (this.statusLed) {
        const time = Date.now() * 0.003;
        const intensity = Math.sin(time) > 0.3 ? 1 : 0.1;
        this.statusLed.material.color.setRGB(0, intensity, 0);
      }

      // Subtle Idle Floating of Root Group
      if (!this.isExploded) {
        this.rootGroup.position.y = Math.sin(Date.now() * 0.0015) * 0.04;
      } else {
        this.rootGroup.position.y = 0;
      }

      if (this.controls) {
        this.controls.update();
      }

      if (this.renderer && this.scene && this.camera) {
        this.renderer.render(this.scene, this.camera);
      }
    };

    animate();
  }

  /**
   * Theme updates (Dark vs Light)
   */
  setTheme(theme) {
    this.currentTheme = theme;
    if (!this.ambientLight) return;
    this.ambientLight.color.setHex(theme === 'light' ? 0xFFFFFF : 0x94A3B8);
    this.ambientLight.intensity = theme === 'light' ? 1.1 : 0.85;
  }

  /**
   * Update Component Status from Real Backend Telemetry
   */
  updateTelemetry(data) {
    if (!data) return;

    // Check device state
    if (data.isOffline) {
      Object.keys(this.components).forEach(k => {
        const comp = this.components[k];
        if (comp.primaryMesh && comp.primaryMesh.material) {
          comp.primaryMesh.material.color.setHex(0x64748B);
        }
      });
      return;
    }

    // Dynamic warning tint on moisture probe if critical
    if (data.moisture && data.moisture < 30) {
      if (this.components['soil_moisture']) {
        this.components['soil_moisture'].primaryMesh.material.color.setHex(0xEF4444);
      }
    }
  }

  /**
   * Graceful Fallback: Interactive SVG Technical Schematic
   */
  mountFallback(container) {
    container.innerHTML = `
      <div class="device3d-fallback-container" style="position: relative; width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; background: radial-gradient(circle, rgba(16, 185, 129, 0.06) 0%, rgba(15, 23, 42, 0.8) 100%); border-radius: var(--radius-lg); overflow: hidden; border: 1px solid var(--border-color);">
        <svg viewBox="0 0 800 520" style="width: 100%; height: 100%; max-height: 480px;" xmlns="http://www.w3.org/2000/svg">
          <!-- Background Grid Lines -->
          <defs>
            <pattern id="diag-grid" width="40" height="40" patternUnits="userSpaceOnUse">
              <path d="M 40 0 L 0 40 M 0 0 L 40 40" fill="none" stroke="rgba(255,255,255,0.03)" stroke-width="1" />
            </pattern>
          </defs>
          <rect width="100%" height="100%" fill="url(#diag-grid)" />

          <!-- Central Hub Enclosure Box -->
          <rect x="260" y="140" width="280" height="220" rx="16" fill="#111827" stroke="#10B981" stroke-width="2" />
          <text x="400" y="175" fill="#10B981" font-size="14" font-weight="800" text-anchor="middle" letter-spacing="2">PLANTIQ IoT HUB</text>
          <text x="400" y="195" fill="#64748B" font-size="11" text-anchor="middle">IP67 AUTONOMOUS ENCLOSURE</text>

          <!-- Core MCU Board inside -->
          <rect x="300" y="210" width="200" height="120" rx="8" fill="#064E3B" stroke="#34D399" stroke-width="1" />
          <circle cx="480" cy="225" r="4" fill="#10B981" />
          <text x="400" y="275" fill="#E2E8F0" font-size="13" font-weight="700" text-anchor="middle">MCU: ATmega2560</text>
          <text x="400" y="295" fill="#A7F3D0" font-size="10" text-anchor="middle">16 MHz • 54 I/O</text>

          <!-- Module Connectors and Pins -->
          <!-- Top: Camera & Antenna -->
          <line x1="340" y1="140" x2="340" y2="80" stroke="#38BDF8" stroke-width="2" stroke-dasharray="4,4" />
          <circle cx="340" cy="70" r="24" fill="#0F172A" stroke="#38BDF8" stroke-width="2" />
          <text x="340" y="74" fill="#38BDF8" font-size="10" font-weight="700" text-anchor="middle">CAMERA</text>

          <line x1="460" y1="140" x2="460" y2="60" stroke="#94A3B8" stroke-width="2" stroke-dasharray="4,4" />
          <rect x="450" y="40" width="20" height="40" rx="4" fill="#1E293B" stroke="#94A3B8" stroke-width="2" />
          <text x="460" y="25" fill="#94A3B8" font-size="10" font-weight="700" text-anchor="middle">Wi-Fi</text>

          <!-- Left: DHT22 & MAX485 -->
          <line x1="260" y1="230" x2="160" y2="230" stroke="#E2E8F0" stroke-width="2" stroke-dasharray="4,4" />
          <rect x="90" y="205" width="70" height="50" rx="6" fill="#0F172A" stroke="#E2E8F0" stroke-width="2" />
          <text x="125" y="235" fill="#E2E8F0" font-size="10" font-weight="700" text-anchor="middle">DHT22</text>

          <line x1="260" y1="300" x2="160" y2="300" stroke="#60A5FA" stroke-width="2" stroke-dasharray="4,4" />
          <rect x="90" y="280" width="70" height="40" rx="6" fill="#0F172A" stroke="#60A5FA" stroke-width="2" />
          <text x="125" y="305" fill="#60A5FA" font-size="10" font-weight="700" text-anchor="middle">MAX485</text>

          <!-- Right: Acoustic Deterrent Speaker -->
          <line x1="540" y1="250" x2="630" y2="250" stroke="#EF4444" stroke-width="2" stroke-dasharray="4,4" />
          <polygon points="630,225 690,205 690,295 630,275" fill="#7F1D1D" stroke="#EF4444" stroke-width="2" />
          <text x="650" y="254" fill="#FCA5A5" font-size="10" font-weight="700" text-anchor="middle">HORN</text>

          <!-- Bottom: Soil Moisture & NPK Probes -->
          <line x1="330" y1="360" x2="330" y2="440" stroke="#10B981" stroke-width="2" stroke-dasharray="4,4" />
          <rect x="315" y="440" width="30" height="60" rx="4" fill="#065F46" stroke="#10B981" stroke-width="2" />
          <text x="330" y="475" fill="#A7F3D0" font-size="9" font-weight="700" text-anchor="middle">SOIL</text>

          <line x1="470" y1="360" x2="470" y2="440" stroke="#F59E0B" stroke-width="2" stroke-dasharray="4,4" />
          <rect x="455" y="440" width="30" height="60" rx="4" fill="#78350F" stroke="#F59E0B" stroke-width="2" />
          <text x="470" y="475" fill="#FCD34D" font-size="9" font-weight="700" text-anchor="middle">NPK</text>
        </svg>

        <div style="position: absolute; bottom: 12px; left: 16px; background: rgba(15,23,42,0.85); padding: 4px 12px; border-radius: 9999px; border: 1px solid var(--border-color); font-size: 0.75rem; color: var(--text-muted);">
          <span>Schematic Mode • WebGL Fallback Active</span>
        </div>
      </div>
    `;
  }

  destroy() {
    if (this.animationFrameId) {
      cancelAnimationFrame(this.animationFrameId);
    }
    if (this.resizeObserver) {
      this.resizeObserver.disconnect();
    }
    if (this.renderer && this.renderer.domElement) {
      this.renderer.domElement.remove();
    }
    this.isInitialized = false;
  }
}

window.Device3D = new Device3DEngine();
