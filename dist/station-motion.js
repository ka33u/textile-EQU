import * as THREE from 'three';
import {PICKS, PICKS_PER_SECOND, shedFrame} from './jacquard-motion.js';

const axes={x:new THREE.Vector3(1,0,0),y:new THREE.Vector3(0,1,0),z:new THREE.Vector3(0,0,1)};

function closedRail(coordinates){
  if(!Array.isArray(coordinates)||coordinates.length<9||coordinates.length%3||!coordinates.every(Number.isFinite))return null;
  const points=[],ends=[];let length=0;
  for(let i=0;i<coordinates.length;i+=3)points.push(new THREE.Vector3().fromArray(coordinates,i));
  for(let i=0;i<points.length;i++){
    length+=points[i].distanceTo(points[(i+1)%points.length]);ends.push(length);
  }
  return length>0?{points,ends,length}:null;
}

function placeCarrier(entry){
  const {points,ends,length}=entry.path, distance=entry.phase*length;
  let lo=0,hi=ends.length-1;
  while(lo<hi){const m=(lo+hi)>>1;if(ends[m]<=distance)lo=m+1;else hi=m}
  const start=lo?ends[lo-1]:0, p=points[lo], q=points[(lo+1)%points.length];
  entry.node.position.lerpVectors(p,q,(distance-start)/(ends[lo]-start||1));
  if(entry.kind==='jacquardChain')entry.node.rotation.x=Math.atan2(q.y-p.y,p.z-q.z);
  else entry.node.rotation.y=Math.atan2(p.z-q.z,q.x-p.x);
}

/** Animate exported mechanisms in the coordinate frame in which the builder placed them. */
export class StationMotion {
  constructor(root){
    this.entries=[];this.byOwner=new Map();this.managedNodes=new Set();this.turn=new THREE.Quaternion();
    this.jacquard=null;this.pickPhase=0;this.joints=[];
    const chainPaths=new Map();
    root.traverse(node=>{
      if(node.userData.jacquardDrive)this.jacquard=node.userData.jacquardDrive;
      if(!node.userData.stationMotion)return;
      const [kind,axis]=node.userData.stationMotion.split(':');
      const entry={node,kind,axis,speed:node.userData.motionSpeed,amplitude:node.userData.motionAmplitude,
        phase:0,rest:node.position.clone(),rotation:node.quaternion.clone()};
      if(kind==='jacquard')entry.column=(node.userData.jacquardEndIndex-1)%PICKS;
      if(kind==='jacquardKnife'||kind==='jacquardRocker')entry.bank=node.userData.jacquardBank;
      if(kind==='jacquardInput')entry.turns=(node.userData.motionTurnsPerPick??1)*(node.userData.motionDirection??1);
      if(kind==='jacquardChain'){
        const owner=node.parent;
        if(!chainPaths.has(owner))chainPaths.set(owner,closedRail(owner.userData.jacquardChainPath));
        entry.path=chainPaths.get(owner);entry.offset=node.userData.motionPhase;entry.travel=owner.userData.motionPathPerPick;
        if(!entry.path||!Number.isFinite(entry.offset)||!Number.isFinite(entry.travel))throw new Error('Invalid jacquard chain geometry');
      }
      if(kind==='jacquardLink'){
        entry.scale=node.scale.clone();entry.length=node.userData.jacquardLinkRestLength;
        this.joints.push(entry);
      }
      if(kind==='travel'){
        entry.path=closedRail(node.userData.motionPath);
        if(!entry.path)return;
        entry.phase=node.userData.motionPhase||0;placeCarrier(entry);
      }
      this.entries.push(entry);this.managedNodes.add(node);
      for(let owner=node;owner;owner=owner.parent){
        if(!owner.userData.driveAnchorId)continue;
        if(!this.byOwner.has(owner))this.byOwner.set(owner,[]);
        this.byOwner.get(owner).push(entry);
      }
    });
    if(this.joints.length){
      const anchors=new Map();
      root.traverse(node=>{if(node.userData.driveAnchorId)anchors.set(node.userData.driveAnchorId,node)});
      this.jointFrames=new Map();
      this.jointStart=new THREE.Vector3();this.jointEnd=new THREE.Vector3();
      for(const joint of this.joints){
        joint.start=anchors.get(joint.node.userData.jacquardLinkStart);
        joint.end=anchors.get(joint.node.userData.jacquardLinkEnd);
        if(!joint.start||!joint.end||!(joint.length>0))throw new Error('Missing jacquard connecting rod endpoint: '+joint.node.name);
        const parent=joint.node.parent;
        if(!this.jointFrames.has(parent))this.jointFrames.set(parent,new THREE.Matrix4());
        joint.inverseParent=this.jointFrames.get(parent);
      }
    }
    this.production=this.entries;this.select(null);
  }
  setRoutes(routes){
    const separateCycles=new Set(),production=new Set();
    for(const route of routes){
      const separate=route.operation==='maintenance'||route.operation==='doffing'||route.operation==='alternate_output'||route.loadUnassigned;
      const target=separate?separateCycles:production;
      for(const step of route.steps)for(const object of step.objects){
        for(const entry of this.byOwner.get(object)||[])target.add(entry);
      }
    }
    this.production=this.entries.filter(e=>!separateCycles.has(e)||production.has(e));
    this.select(null);
  }
  select(scopes){
    if(scopes===null){this.active=this.production;this.poseJacquard();return}
    if(this.jacquard&&scopes.some(route=>route.graph?.kind==='control_signal')){
      // Loom phase continues while the selected overlay explains the control circuit.
      this.active=this.production;this.poseJacquard();return;
    }
    const entries=new Set();
    for(const route of scopes){
      if(route.loadUnassigned)continue;
      if(!route.motors.length&&!(route.actuation==='pneumatic'&&route.evidence.status==='public_confirmed'))continue;
      for(const step of route.steps)for(const node of step.objects){
        for(const entry of this.byOwner.get(node)||[])entries.add(entry);
      }
    }
    this.active=[...entries];
    this.poseJacquard();
  }
  poseJacquard(){
    if(!this.jacquard)return;
    const frame=this.frame=shedFrame(this.pickPhase);
    for(const e of this.active){
      if(e.kind==='jacquard')e.node.position[e.axis]=e.rest[e.axis]+e.amplitude*frame.heights[e.column];
      else if(e.kind==='jacquardKnife')e.node.position[e.axis]=e.rest[e.axis]+e.amplitude*frame.banks[e.bank];
      else if(e.kind==='jacquardRocker'){
        const angle=(2*frame.banks[e.bank]-1)*e.amplitude*(e.node.userData.motionDirection??1);
        e.node.quaternion.copy(e.rotation).multiply(this.turn.setFromAxisAngle(axes[e.axis],angle));
      }
      else if(e.kind==='jacquardInput'){
        const angle=this.pickPhase*2*Math.PI*e.turns;
        e.node.quaternion.copy(e.rotation).multiply(this.turn.setFromAxisAngle(axes[e.axis],angle));
      }
      else if(e.kind==='jacquardChain'){
        e.phase=((e.offset+this.pickPhase*e.travel)%1+1)%1;placeCarrier(e);
      }
    }
    if(this.jointFrames)for(const [parent,inverse] of this.jointFrames){
      parent.updateWorldMatrix(true,false);
      inverse.copy(parent.matrixWorld).invert();
    }
    for(const joint of this.joints){
      const {node,start,end,inverseParent}=joint;
      const a=start.getWorldPosition(this.jointStart).applyMatrix4(inverseParent);
      const b=end.getWorldPosition(this.jointEnd).applyMatrix4(inverseParent);
      node.position.lerpVectors(a,b,.5);
      b.sub(a);
      node.scale[joint.axis]=joint.scale[joint.axis]*b.length()/joint.length;
      node.quaternion.setFromUnitVectors(axes[joint.axis],b.normalize());
    }
  }
  setPick(phase){
    this.pickPhase=phase;
    this.poseJacquard();
  }
  update(delta){
    if(!delta)return;
    if(this.jacquard)this.setPick(this.pickPhase+delta*PICKS_PER_SECOND);
    for(const e of this.active){
      if(e.kind.startsWith('jacquard'))continue;
      if(e.kind==='travel'){
        e.phase=((e.phase+delta*e.speed)%1+1)%1;placeCarrier(e);continue;
      }
      e.phase=(e.phase+delta*e.speed)%(2*Math.PI);
      if(e.kind==='translate')e.node.position[e.axis]=e.rest[e.axis]+e.amplitude*Math.sin(e.phase);
      else {
        const angle=e.kind==='oscillate'?e.amplitude*Math.sin(e.phase):e.phase;
        e.node.quaternion.copy(e.rotation).multiply(this.turn.setFromAxisAngle(axes[e.axis],angle));
      }
    }
  }
  dispose(){
    for(const e of this.entries){e.node.position.copy(e.rest);e.node.quaternion.copy(e.rotation);if(e.scale)e.node.scale.copy(e.scale)}
  }
}
