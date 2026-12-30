import mongoose from 'mongoose';
const restaurantSchema=new mongoose.Schema({name:{type:String,required:true},description:String,cuisine:[String],address:String,city:String,image:String,owner:{type:mongoose.Schema.Types.ObjectId,ref:'User',required:true},isOpen:{type:Boolean,default:true},deliveryFee:{type:Number,default:30},rating:{type:Number,default:4.5}},{timestamps:true});
export default mongoose.model('Restaurant',restaurantSchema);
