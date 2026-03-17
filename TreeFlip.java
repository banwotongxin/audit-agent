import java.util.*;

class TreeNode {
    int val;
    TreeNode left;
    TreeNode right;
    
    TreeNode(int val) {
        this.val = val;
    }
}

public class TreeFlip {
    
    /**
     * 左右镜像：交换每个节点的左右子树
     */
    public static TreeNode mirror(TreeNode root) {
        if (root == null) {
            return null;
        }
        
        TreeNode temp = root.left;
        root.left = root.right;
        root.right = temp;
        
        mirror(root.left);
        mirror(root.right);
        
        return root;
    }
    
    /**
     * 上下翻转：沿着左路径递归，将父子关系反转
     * 左子节点提升为父节点，原父节点变为右子节点，原右子节点变为左子节点
     */
    public static TreeNode flipUpDown(TreeNode root) {
        if (root == null || root.left == null) {
            return root;
        }
        
        // 递归翻转：沿着左路径向下，左子节点将成为新根
        TreeNode newRoot = flipUpDown(root.left);
        
        // 重新组织节点关系：
        // 原左子节点的左子节点 = 原右子节点
        // 原左子节点的右子节点 = 原父节点
        root.left.left = root.right;
        root.left.right = root;
        
        // 断开当前节点的旧连接
        root.left = null;
        root.right = null;
        
        return newRoot;
    }
    
    /**
     * 先左右镜像，再上下翻转
     */
    public static TreeNode flipTree(TreeNode root) {
        if (root == null) {
            return null;
        }
        
        // 步骤1：左右镜像
        root = mirror(root);
        
        // 步骤2：上下翻转
        root = flipUpDown(root);
        
        return root;
    }
    
    /**
     * 层序遍历打印二叉树
     */
    public static void printTree(TreeNode root) {
        if (root == null) {
            System.out.println("空树");
            return;
        }
        
        Queue<TreeNode> queue = new LinkedList<>();
        queue.offer(root);
        
        while (!queue.isEmpty()) {
            int size = queue.size();
            List<String> level = new ArrayList<>();
            
            for (int i = 0; i < size; i++) {
                TreeNode node = queue.poll();
                if (node != null) {
                    level.add(String.valueOf(node.val));
                    queue.offer(node.left);
                    queue.offer(node.right);
                } else {
                    level.add("null");
                }
            }
            
            // 如果这一层全是null，说明已经到底了
            boolean allNull = true;
            for (String s : level) {
                if (!s.equals("null")) {
                    allNull = false;
                    break;
                }
            }
            if (allNull) {
                break;
            }
            
            System.out.println(String.join(" ", level));
        }
    }
    
    /**
     * 详细演示上下翻转过程
     */
    public static void demonstrateFlipUpDown() {
        System.out.println("========== 上下翻转详细演示 ==========");
        System.out.println("\n原始树结构：");
        System.out.println("       1");
        System.out.println("      / \\");
        System.out.println("     2   3");
        System.out.println("    / \\");
        System.out.println("   4   5");
        
        TreeNode root = new TreeNode(1);
        root.left = new TreeNode(2);
        root.right = new TreeNode(3);
        root.left.left = new TreeNode(4);
        root.left.right = new TreeNode(5);
        
        System.out.println("\n层序遍历：");
        printTree(root);
        
        System.out.println("\n--- 上下翻转过程详解 ---");
        System.out.println("\n规则：沿着左路径递归，将父子关系反转");
        System.out.println("  - 左子节点提升为父节点");
        System.out.println("  - 原父节点变为右子节点");
        System.out.println("  - 原右子节点变为左子节点");
        
        System.out.println("\n递归调用栈（从下往上）：");
        System.out.println("1. flipUpDown(4): 4没有左子节点，返回4");
        System.out.println("2. flipUpDown(2):");
        System.out.println("   - 递归调用 flipUpDown(2.left) = flipUpDown(4)，返回4");
        System.out.println("   - 2.left.left = 2.right = 5  (原右子节点5成为4的左子节点)");
        System.out.println("   - 2.left.right = 2          (原父节点2成为4的右子节点)");
        System.out.println("   - 断开2的旧连接：2.left=null, 2.right=null");
        System.out.println("   - 返回新根4");
        System.out.println("   此时结构：");
        System.out.println("         4");
        System.out.println("        / \\");
        System.out.println("       5   2");
        System.out.println("3. flipUpDown(1):");
        System.out.println("   - 递归调用 flipUpDown(1.left) = flipUpDown(2)，返回4");
        System.out.println("   - 1.left.left = 1.right = 3  (原右子节点3成为2的左子节点)");
        System.out.println("   - 1.left.right = 1           (原父节点1成为2的右子节点)");
        System.out.println("   - 断开1的旧连接：1.left=null, 1.right=null");
        System.out.println("   - 返回新根4");
        System.out.println("   最终结构：");
        System.out.println("         4");
        System.out.println("        / \\");
        System.out.println("       2   5");
        System.out.println("      / \\");
        System.out.println("     1   3");
        
        TreeNode flipped = flipUpDown(root);
        
        System.out.println("\n翻转后的层序遍历：");
        printTree(flipped);
    }
    
    /**
     * 测试主函数
     */
    public static void main(String[] args) {
        // 详细演示上下翻转
        demonstrateFlipUpDown();
        
        System.out.println("\n\n========== 完整流程演示 ==========");
        
        // 重新构建测试树
        TreeNode root = new TreeNode(1);
        root.left = new TreeNode(2);
        root.right = new TreeNode(3);
        root.left.left = new TreeNode(4);
        root.left.right = new TreeNode(5);
        
        System.out.println("\n原始树（层序遍历）：");
        printTree(root);
        
        System.out.println("\n翻转后的树（先左右镜像，再上下翻转）：");
        TreeNode flipped = flipTree(root);
        printTree(flipped);
    }
}
