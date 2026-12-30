import {Router} from 'express';import Restaurant from '../models/Restaurant.js';import Food from '../models/Food.js';import {protect,allow} from '../middleware/auth.js';
const r=Router();
r.get('/',async(req,res)=>{const q=req.query.q||'';const rows=await Restaurant.find({isOpen:true,$or:[{name:new RegExp(q,'i')},{cuisine:new RegExp(q,'i')},{city:new RegExp(q,'i')}]}).sort({rating:-1});res.json(rows);});
r.get('/:id',async(req,res)=>{const restaurant=await Restaurant.findById(req.params.id);if(!restaurant)return res.status(404).json({message:'Restaurant not found'});const menu=await Food.find({restaurant:restaurant._id,available:true});res.json({restaurant,menu});});
r.post('/',protect,allow('restaurant','admin'),async(req,res)=>{const restaurant=await Restaurant.create({...req.body,owner:req.user._id});if(req.user.role==='restaurant'){req.user.restaurant=restaurant._id;await req.user.save();}res.status(201).json(restaurant);});
r.patch('/:id',protect,allow('restaurant','admin'),async(req,res)=>{const item=await Restaurant.findOneAndUpdate({_id:req.params.id,...(req.user.role==='admin'?{}:{owner:req.user._id})},req.body,{new:true,runValidators:true});if(!item)return res.status(404).json({message:'Restaurant not found'});res.json(item);});
export default r;
