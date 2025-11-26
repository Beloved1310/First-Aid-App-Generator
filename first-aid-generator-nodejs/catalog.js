/**
 * First-Aid Catalog
 * 
 * CONSTRAIN: Provides verified first-aid procedures for retrieval and validation
 */

export const FIRST_AID_CATALOG = {
  bleeding: {
    keywords: ['bleeding', 'blood', 'cut', 'wound', 'laceration', 'hemorrhage', 'gash'],
    adult: {
      immediate_actions: [
        'Call emergency services immediately if bleeding is severe',
        'Apply direct pressure to the wound with a clean cloth',
        'Do not remove any embedded objects',
        'Elevate the injured area above heart level if possible'
      ],
      steps: [
        'Control the bleeding: Apply firm, direct pressure with a clean cloth or bandage',
        'Position the person: Have them lie down if possible, elevate the bleeding area',
        'Monitor vital signs: Watch for signs of shock (pale skin, rapid pulse, weakness)'
      ],
      seek_help: [
        'Bleeding doesn\'t stop after 15 minutes of direct pressure',
        'Blood is spurting or flowing heavily',
        'Signs of shock appear'
      ],
      warnings: [
        'Never remove embedded objects (glass, knives, etc.)',
        'Don\'t use a tourniquet unless trained'
      ]
    },
    child: {
      immediate_actions: [
        'Call emergency services immediately - children lose blood faster than adults',
        'Stay calm - your composure helps the child',
        'Apply gentle but firm pressure with clean cloth'
      ],
      steps: [
        'Control bleeding gently: Use lighter pressure than for adults',
        'Keep child calm: Speak in soothing voice, comfort and reassure',
        'Monitor closely: Children can deteriorate quickly'
      ],
      seek_help: [
        'Any significant bleeding in children needs medical attention',
        'Child becomes drowsy or unresponsive'
      ],
      warnings: [
        'Children lose blood volume faster than adults',
        'Lower threshold for calling emergency services'
      ]
    }
  },
  choking: {
    keywords: ['choking', 'choke', 'swallowed', 'stuck throat', 'can\'t breathe', 'object stuck'],
    adult: {
      immediate_actions: [
        'Encourage coughing if person can still speak/cough',
        'If unable to cough/speak, prepare for Heimlich maneuver',
        'Call for help immediately'
      ],
      steps: [
        'Assess the situation: Can they speak, cough, or breathe?',
        'Heimlich Maneuver: Stand behind, place arms around waist, give quick upward thrusts',
        'If person becomes unconscious: Lower to ground, begin CPR'
      ],
      seek_help: [
        'Call emergency services immediately for complete obstruction',
        'Even if object is removed, seek medical attention'
      ],
      warnings: [
        'Don\'t perform blind finger sweeps',
        'Pregnant women and obese individuals need chest thrusts instead'
      ]
    },
    child: {
      immediate_actions: [
        'For infants under 1 year: Use back blows and chest compressions',
        'For children over 1: Modified Heimlich maneuver',
        'Call emergency services immediately'
      ],
      steps: [
        'For Infants: Hold baby face down, give 5 back blows, then 5 chest compressions',
        'For Children: Kneel behind child, use gentler pressure than adults'
      ],
      seek_help: [
        'Call emergency services immediately',
        'Any choking in children is serious'
      ],
      warnings: [
        'Never use full adult force on children',
        'For infants, never perform abdominal thrusts'
      ]
    }
  },
  unconscious: {
    keywords: ['unconscious', 'unresponsive', 'passed out', 'fainted', 'not responding', 'collapse'],
    adult: {
      immediate_actions: [
        'Check responsiveness by tapping shoulders and shouting',
        'Call emergency services immediately',
        'Check for breathing and pulse'
      ],
      steps: [
        'Check responsiveness: Tap shoulders firmly and shout \'Are you okay?\'',
        'Position the person: If breathing normally, use recovery position',
        'If not breathing - Start CPR: 30 compressions, then 2 rescue breaths'
      ],
      seek_help: [
        'Call emergency services immediately for any unconscious person',
        'Continue CPR until professionals arrive'
      ],
      warnings: [
        'Don\'t move person if neck/spine injury suspected',
        'Don\'t give food or water'
      ]
    },
    child: {
      immediate_actions: [
        'Gently tap and call child\'s name',
        'Call emergency services immediately',
        'Check breathing - children breathe faster than adults'
      ],
      steps: [
        'Assess the child: Gently tap and call their name',
        'Recovery position (if breathing): Place child on side, support head',
        'CPR if not breathing: Use one or two hands, compress 1/3 depth of chest'
      ],
      seek_help: [
        'Any unconscious child needs immediate emergency care',
        'Call emergency services first, then begin care'
      ],
      warnings: [
        'Children can deteriorate rapidly',
        'Use appropriate force for child\'s size'
      ]
    }
  },
  burn: {
    keywords: ['burn', 'burned', 'fire', 'hot', 'scalded', 'chemical burn', 'electrical burn'],
    adult: {
      immediate_actions: [
        'Remove from heat source safely',
        'Cool the burn with cool (not cold) water for 10-20 minutes',
        'Remove jewelry/tight clothing before swelling occurs'
      ],
      steps: [
        'Stop the burning process: Remove from heat source, cool with running water',
        'Assess the burn: First degree (red, painful), Second degree (blisters), Third degree (white/charred)',
        'Provide first aid: Cover with sterile, non-stick bandage'
      ],
      seek_help: [
        'Burns larger than palm of hand',
        'Third-degree burns of any size',
        'Burns on face, hands, feet, or genitals'
      ],
      warnings: [
        'Never use ice, butter, or oil',
        'Don\'t break blisters'
      ]
    },
    child: {
      immediate_actions: [
        'Remove child from danger immediately',
        'Cool burn with lukewarm water for 10-20 minutes',
        'Comfort and reassure the child'
      ],
      steps: [
        'Safety first: Remove child from heat source',
        'Cooling the burn: Run lukewarm water over burn for 10-15 minutes',
        'Comfort measures: Keep child calm and warm'
      ],
      seek_help: [
        'Any burn larger than child\'s palm',
        'Burns on face, hands, feet, or diaper area',
        'Any burn that looks white or charred'
      ],
      warnings: [
        'Children have thinner skin - burns can be deeper',
        'Lower threshold for seeking medical care'
      ]
    }
  },
  fracture: {
    keywords: ['broken', 'fracture', 'snap', 'bone', 'twisted', 'can\'t move', 'deformed'],
    adult: {
      immediate_actions: [
        'Do not move the injured person unless in immediate danger',
        'Call emergency services for suspected fractures',
        'Support the injured area'
      ],
      steps: [
        'Assess the injury: Look for deformity, swelling, or obvious breaks',
        'Immobilize the area: Support above and below the suspected fracture',
        'Manage pain and shock: Keep person still and comfortable'
      ],
      seek_help: [
        'All suspected fractures need medical evaluation',
        'Open fractures (bone visible) need immediate care'
      ],
      warnings: [
        'Don\'t move person unless absolutely necessary',
        'Don\'t try to push protruding bones back in'
      ]
    },
    child: {
      immediate_actions: [
        'Keep child as still as possible',
        'Comfort and reassure - fear can worsen pain',
        'Call emergency services immediately'
      ],
      steps: [
        'Calm the child: Speak in soothing voice, don\'t promise it won\'t hurt',
        'Support the injury: Use pillows or blankets for support',
        'Prepare for transport: Keep child warm, monitor breathing'
      ],
      seek_help: [
        'All suspected fractures in children need immediate medical care',
        'Children\'s bones heal differently than adults'
      ],
      warnings: [
        'Children may not be able to describe pain accurately',
        'Fractures can be less obvious in children'
      ]
    }
  }
};

export const EMERGENCY_CONTACTS = {
  'United States': '911',
  'United Kingdom': '999 or 112',
  'Canada': '911',
  'Australia': '000',
  'Germany': '112',
  'France': '112',
  'India': '102 (Ambulance), 108 (Emergency)',
  'Nigeria': '199 or 112',
  'South Africa': '10177',
  'Japan': '119',
  'China': '120 (Medical Emergency)'
};

