import * as THREE from 'three';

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
  entry.node.rotation.y=Math.atan2(p.z-q.z,q.x-p.x);
}

/** Animate exported mechanisms in the coordinate frame in which the builder placed them. */
export class StationMotion {
  constructor(root){
    this.entries=[];this.byOwner=new Map();this.managedNodes=new Set();this.turn=new THREE.Quaternion();
    root.traverse(node=>{
      if(!node.userData.stationMotion)return;
      const [kind,axis]=node.userData.stationMotion.split(':');
      const entry={node,kind,axis,speed:node.userData.motionSpeed,amplitude:node.userData.motionAmplitude,
        phase:0,rest:node.position.clone(),rotation:node.quaternion.clone()};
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
    if(scopes===null){this.active=this.production;return}
    const entries=new Set();
    for(const route of scopes){
      if(route.loadUnassigned)continue;
      if(!route.motors.length&&!(route.actuation==='pneumatic'&&route.evidence.status==='public_confirmed'))continue;
      for(const step of route.steps)for(const node of step.objects){
        for(const entry of this.byOwner.get(node)||[])entries.add(entry);
      }
    }
    this.active=[...entries];
  }
  update(delta){
    if(!delta)return;
    for(const e of this.active){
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
    for(const e of this.entries){e.node.position.copy(e.rest);e.node.quaternion.copy(e.rotation)}
  }
}
