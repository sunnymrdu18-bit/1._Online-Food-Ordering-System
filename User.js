import mongoose from 'mongoose';
const userSchema=new mongoose.Schema({name:{type:String,required:true,trim:true},email:{type:String,required:true,unique:true,lowercase:true},password:{type:String,required:true,select:false},phone:String,role:{type:String,enum:['customer','restaurant','admin'],default:'customer'},restaurant:{type:mongoose.Schema.Types.ObjectId,ref:'Restaurant'}},{timestamps:true});
export default mongoose.model('User',userSchema);
