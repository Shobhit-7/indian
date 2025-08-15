import cv2
import numpy as np
from PIL import Image
import json
import math
import time
from skimage.feature import canny
from skimage.transform import hough_circle, hough_circle_peaks

def validate_indian_flag(image_path):
    
    start_time = time.time()
    
    
    img = cv2.imread(image_path)
    if img is None:
        return {"error": "not valid"}
    
    
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    height, width, _ = img_rgb.shape
    
    
    result = {
        "aspect_ratio": {},
        "colors": {
            "saffron": {},
            "white": {},
            "green": {},
            "chakra_blue": {}
        },
        "stripe_proportion": {},
        "chakra_position": {},
        "chakra_spokes": {}
    }
    
    
    actual_ratio = width / height
    expected_ratio = 3 / 2
    ratio_tolerance = 0.01  # 1%
    
    if abs(actual_ratio - expected_ratio) <= expected_ratio * ratio_tolerance:
        result["aspect_ratio"]["status"] = "pass"
    else:
        result["aspect_ratio"]["status"] = "fail"
    result["aspect_ratio"]["actual"] = f"{actual_ratio:.2f}"
    
    
    
    standard_colors = {
        "saffron": np.array([255, 153, 51]),    
        "white": np.array([255, 255, 255]),     
        "green": np.array([19, 136, 8]),        
        "chakra_blue": np.array([0, 0, 128])    
    }
    color_tolerance = 0.05  
    
    
    stripe_height = height // 3
    
    
    saffron_region = img_rgb[:stripe_height, :]
    avg_saffron = np.mean(saffron_region, axis=(0, 1))
    
    
    white_region = img_rgb[stripe_height:2*stripe_height, :]
    avg_white = np.mean(white_region, axis=(0, 1))
    
    
    green_region = img_rgb[2*stripe_height:, :]
    avg_green = np.mean(green_region, axis=(0, 1))
    
    
    for color_name, avg_color in [("saffron", avg_saffron), ("white", avg_white), ("green", avg_green)]:
        standard = standard_colors[color_name]
        deviation = np.linalg.norm(avg_color - standard) / np.linalg.norm(standard)
        
        if deviation <= color_tolerance:
            result["colors"][color_name]["status"] = "pass"
        else:
            result["colors"][color_name]["status"] = "fail"
        result["colors"][color_name]["deviation"] = f"{deviation*100:.1f}%"
    
    
    
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    
    
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    
    
    gradient_magnitude = np.sqrt(sobelx**2 + sobely**2)
    
    
    vertical_gradient = np.mean(gradient_magnitude, axis=1)
    
    
    vertical_gradient = cv2.GaussianBlur(vertical_gradient, (5, 1), 0)
    
    
    peak_indices = []
    for i in range(1, len(vertical_gradient)-1):
        if vertical_gradient[i] > vertical_gradient[i-1] and vertical_gradient[i] > vertical_gradient[i+1]:
            if vertical_gradient[i] > np.mean(vertical_gradient) * 1.5:  # 阈值处理
                peak_indices.append(i)
    
    
    if len(peak_indices) >= 2:
        first_boundary = peak_indices[0]
        second_boundary = peak_indices[1]
        
        
        top_stripe_ratio = first_boundary / height
        middle_stripe_ratio = (second_boundary - first_boundary) / height
        bottom_stripe_ratio = (height - second_boundary) / height
        
        
        expected_ratio = 1/3
        ratio_tolerance = 0.01  # 1%
        
        top_pass = abs(top_stripe_ratio - expected_ratio) <= expected_ratio * ratio_tolerance
        middle_pass = abs(middle_stripe_ratio - expected_ratio) <= expected_ratio * ratio_tolerance
        bottom_pass = abs(bottom_stripe_ratio - expected_ratio) <= expected_ratio * ratio_tolerance
        
        if top_pass and middle_pass and bottom_pass:
            result["stripe_proportion"]["status"] = "pass"
        else:
            result["stripe_proportion"]["status"] = "fail"
            
        result["stripe_proportion"]["top"] = f"{top_stripe_ratio:.2f}"
        result["stripe_proportion"]["middle"] = f"{middle_stripe_ratio:.2f}"
        result["stripe_proportion"]["bottom"] = f"{bottom_stripe_ratio:.2f}"
    else:
        
        result["stripe_proportion"]["status"] = "fail"
        result["stripe_proportion"]["error"] = "无法检测到条纹边界"
        result["stripe_proportion"]["top"] = "0.33"
        result["stripe_proportion"]["middle"] = "0.33"
        result["stripe_proportion"]["bottom"] = "0.34"
    
    
    
    white_strip = img_rgb[stripe_height:2*stripe_height, :]
    
    
    white_gray = cv2.cvtColor(white_strip, cv2.COLOR_RGB2GRAY)
    
    
    white_gray = cv2.GaussianBlur(white_gray, (5, 5), 0)
    
    
    edges = canny(white_gray, sigma=2)
    
    
    hough_radii = np.arange(int(stripe_height * 0.3), int(stripe_height * 0.4), 2)
    hough_res = hough_circle(edges, hough_radii)
    
    
    accums, cx, cy, radii = hough_circle_peaks(hough_res, hough_radii, total_num_peaks=1)
    
    if len(cx) > 0:
        
        chakra_center_x = cx[0]
        chakra_center_y = cy[0]
        chakra_radius = radii[0]
        
        
        expected_center_x = width // 2
        expected_center_y = stripe_height // 2
        
        offset_x = abs(chakra_center_x - expected_center_x)
        offset_y = abs(chakra_center_y - expected_center_y)
        
        
        if offset_x <= 5 and offset_y <= 5:
            result["chakra_position"]["status"] = "pass"
        else:
            result["chakra_position"]["status"] = "fail"
            
        result["chakra_position"]["offset_x"] = f"{offset_x}px"
        result["chakra_position"]["offset_y"] = f"{offset_y}px"
        
        
        expected_diameter = stripe_height * 3 / 4
        actual_diameter = chakra_radius * 2
        diameter_tolerance = 0.05  # 5%
        
        diameter_ratio = actual_diameter / expected_diameter
        if abs(diameter_ratio - 1) <= diameter_tolerance:
            diameter_pass = True
        else:
            diameter_pass = False
        
        
        mask = np.zeros_like(white_gray)
        cv2.circle(mask, (chakra_center_x, chakra_center_y), chakra_radius, 255, -1)
        chakra_region = cv2.bitwise_and(white_gray, white_gray, mask=mask)
        
        
        _, chakra_binary = cv2.threshold(chakra_region, 200, 255, cv2.THRESH_BINARY_INV)
        
        
        lines = cv2.HoughLinesP(chakra_binary, 1, np.pi/180, threshold=10, minLineLength=chakra_radius//2, maxLineGap=5)
        
        if lines is not None:
            
            angles = []
            for line in lines:
                x1, y1, x2, y2 = line[0]
                angle = math.atan2(y2 - y1, x2 - x1) * 180 / np.pi
                
                center_distance = abs(math.sqrt((x1 - chakra_center_x)**2 + (y1 - chakra_center_y)**2) - chakra_radius)
                if center_distance < chakra_radius * 0.2:  
                    angles.append(angle)
            
            
            angle_bins = np.zeros(24)
            for angle in angles:
                
                normalized_angle = (angle + 360) % 360
                
                bin_index = int(normalized_angle / 15) % 24
                angle_bins[bin_index] += 1
            
            
            spoke_count = np.sum(angle_bins > 0)
            
            if spoke_count == 24:
                result["chakra_spokes"]["status"] = "pass"
            else:
                result["chakra_spokes"]["status"] = "fail"
            result["chakra_spokes"]["detected"] = spoke_count
        else:
            result["chakra_spokes"]["status"] = "fail"
            result["chakra_spokes"]["error"] = "无法检测到辐条"
    else:
        result["chakra_position"]["status"] = "fail"
        result["chakra_position"]["error"] = "无法检测到阿育王轮"
        result["chakra_spokes"]["status"] = "fail"
        result["chakra_spokes"]["error"] = "无法检测到阿育王轮"
    
    
    processing_time = time.time() - start_time
    if processing_time > 3:
        result["warning"] = f"处理时间超过3秒限制: {processing_time:.2f}秒"
    
    return result